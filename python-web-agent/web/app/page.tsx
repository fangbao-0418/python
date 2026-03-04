"use client";

import {
  CopilotKitProvider,
  useCopilotReadable,
  useCopilotAction
} from "@copilotkit/react-core";
import { CopilotSidebar } from "@copilotkit/react-ui";

function Workspace() {
  useCopilotReadable({
    description: "Current workspace context and objectives",
    value: {
      product: "CopilotKit + CrewAI Agent",
      goals: [
        "Resolve customer tickets",
        "Coordinate agent handoffs",
        "Publish final response"
      ],
      constraints: ["Keep answers concise", "Surface risks and blockers"]
    }
  });

  useCopilotAction({
    name: "set_priority",
    description: "Set the priority focus for the ops session.",
    parameters: [
      {
        name: "priority",
        description: "A short priority label",
        required: true
      }
    ],
    handler: async ({ priority }) => {
      return `Priority set to: ${priority}`;
    }
  });

  return (
    <section className="layout-right">
      <div className="panel">
        <div className="workspace-header">
          <div>
            <div className="section-title">Live Console</div>
            <div className="title" style={{ fontSize: 26 }}>
              Ops Command Center
            </div>
          </div>
          <div className="badge">Connected</div>
        </div>

        <div className="metric-grid">
          <div className="metric">
            <strong>8</strong>
            <span>Open Tasks</span>
          </div>
          <div className="metric">
            <strong>3</strong>
            <span>Agents Live</span>
          </div>
          <div className="metric">
            <strong>12m</strong>
            <span>Avg SLA</span>
          </div>
          <div className="metric">
            <strong>96%</strong>
            <span>Confidence</span>
          </div>
        </div>
      </div>

      <div className="panel">
        <div className="section-title">Execution Board</div>
        <div className="board">
          <div className="column">
            <h3>Queue</h3>
            <div className="card">
              <h4>Onboarding FAQ refresh</h4>
              <p>Awaiting agent brief + doc links.</p>
            </div>
            <div className="card">
              <h4>Billing dispute escalation</h4>
              <p>Need policy summary and response draft.</p>
            </div>
          </div>
          <div className="column">
            <h3>In Progress</h3>
            <div className="card">
              <h4>Security incident report</h4>
              <p>Agent collecting logs, preparing summary.</p>
            </div>
            <div className="card">
              <h4>Renewal pricing request</h4>
              <p>Negotiation playbook + email template.</p>
            </div>
          </div>
          <div className="column">
            <h3>Ready</h3>
            <div className="card">
              <h4>Migration plan review</h4>
              <p>Ready for approval and dispatch.</p>
            </div>
          </div>
        </div>
      </div>

      <div className="panel">
        <div className="section-title">Ops Prompt</div>
        <div className="chat-shell">
          <textarea
            className="ops-textarea"
            placeholder="Direct the crew in the Copilot sidebar: assign tasks, request summaries, or approve responses."
            rows={4}
          />
        </div>
      </div>

      <div className="panel">
        <div className="section-title">Event Stream</div>
        <div className="log">
          <div className="log-item">
            <strong>Research Agent</strong>
            Collected policy references for billing dispute escalation.
          </div>
          <div className="log-item">
            <strong>Drafting Agent</strong>
            Prepared response template for renewal pricing request.
          </div>
          <div className="log-item">
            <strong>Supervisor</strong>
            Waiting on approval for migration plan summary.
          </div>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  return (
    <CopilotKitProvider runtimeUrl="http://localhost:8000/copilotkit">
      <CopilotSidebar
        defaultOpen
        labels={{
          title: "CrewAI Copilot",
          initial: "Describe what you want the agent to do."
        }}
      />
      <main>
        <section className="layout-left">
          <div className="panel hero">
            <div className="badges">
              <span className="badge">Ops Console</span>
              <span className="badge">CrewAI Flow</span>
              <span className="badge">CopilotKit UI</span>
            </div>
            <div className="title">Multi-agent ops desk</div>
            <p className="sub">
              This view is designed for business execution: keep handoffs
              explicit, track SLA, and show which agent owns each task.
            </p>
          </div>

          <div className="panel">
            <div className="section-title">Agent Roster</div>
            <div className="team-list">
              <div className="team-card">
                <div>
                  <h4>Supervisor</h4>
                  <p>Routes tasks, resolves conflicts, final approvals.</p>
                </div>
                <span className="status-pill">Active</span>
              </div>
              <div className="team-card">
                <div>
                  <h4>Research Agent</h4>
                  <p>Finds sources, policy, and context.</p>
                </div>
                <span className="status-pill">Active</span>
              </div>
              <div className="team-card">
                <div>
                  <h4>Drafting Agent</h4>
                  <p>Writes customer-facing responses.</p>
                </div>
                <span className="status-pill warn">Awaiting</span>
              </div>
            </div>
          </div>

          <div className="panel">
            <div className="section-title">Escalation Path</div>
            <ul className="list">
              <li>Step 1: Triage by urgency and customer impact.</li>
              <li>Step 2: Supervisor assigns agents and deadlines.</li>
              <li>Step 3: Draft reviewed with policy notes attached.</li>
              <li>Step 4: Approval before dispatch.</li>
            </ul>
          </div>
        </section>

        <Workspace />
      </main>
    </CopilotKitProvider>
  );
}
