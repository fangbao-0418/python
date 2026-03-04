import asyncio
import copy
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from ag_ui.core import RunAgentInput, EventType, RunErrorEvent
from ag_ui.encoder import EventEncoder
import ag_ui_crewai.endpoint as ag_endpoint
from ag_ui_crewai import add_crewai_flow_fastapi_endpoint
from .flow import ChatFlow

app = FastAPI(title="CopilotKit CrewAI Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True}

@app.get("/copilotkit/info")
def copilotkit_info():
    return {
        "agents": [
            {
                "id": "default",
                "name": "CrewAI Default",
                "description": "Single-agent CrewAI flow"
            }
        ]
    }

flow = ChatFlow()


def _ensure_event_listener() -> None:
    if ag_endpoint.GLOBAL_EVENT_LISTENER is None:
        ag_endpoint.GLOBAL_EVENT_LISTENER = ag_endpoint.FastAPICrewFlowEventListener()


async def _run_flow(input_data: RunAgentInput, request: Request):
    _ensure_event_listener()
    flow_copy = copy.deepcopy(flow)

    accept_header = request.headers.get("accept")
    encoder = EventEncoder(accept=accept_header)

    inputs = ag_endpoint.crewai_prepare_inputs(
        state=input_data.state,
        messages=input_data.messages,
        tools=input_data.tools,
    )
    inputs["id"] = input_data.thread_id

    async def event_generator():
        queue = await ag_endpoint.create_queue(flow_copy)
        token = ag_endpoint.flow_context.set(flow_copy)
        try:
            asyncio.create_task(flow_copy.kickoff_async(inputs=inputs))

            while True:
                item = await queue.get()
                if item is None:
                    break

                if item.type in (EventType.RUN_STARTED, EventType.RUN_FINISHED):
                    item.thread_id = input_data.thread_id
                    item.run_id = input_data.run_id

                yield encoder.encode(item)
        except Exception as exc:  # pylint: disable=broad-exception-caught
            yield encoder.encode(
                RunErrorEvent(
                    type=EventType.RUN_ERROR,
                    thread_id=input_data.thread_id,
                    run_id=input_data.run_id,
                    error=str(exc),
                )
            )
        finally:
            await ag_endpoint.delete_queue(flow_copy)
            ag_endpoint.flow_context.reset(token)

    return StreamingResponse(event_generator(), media_type=encoder.get_content_type())


@app.post("/copilotkit")
async def copilotkit_runtime(request: Request):
    payload = await request.json()
    if isinstance(payload, dict) and payload.get("method") == "info":
        return copilotkit_info()

    if isinstance(payload, dict) and payload.get("method") in {"agent/connect", "agent/disconnect"}:
        return {"ok": True}

    if isinstance(payload, dict) and "method" in payload:
        if isinstance(payload.get("body"), dict):
            payload = payload["body"]
        elif isinstance(payload.get("params"), dict):
            payload = payload["params"]

    try:
        input_data = RunAgentInput.model_validate(payload)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return await _run_flow(input_data, request)


# Keep the classic endpoint available for direct AG-UI callers if needed.
add_crewai_flow_fastapi_endpoint(app, flow, path="/copilotkit/run")
