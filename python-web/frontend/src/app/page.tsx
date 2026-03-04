"use client";

import { useEffect, useMemo, useState } from "react";

const apiBase = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

type StatusResponse = {
  task_id: string;
  ready: boolean;
  status: string;
  message?: string | null;
  progress?: number | null;
};

export default function Home() {
  const [taskId, setTaskId] = useState("");
  const [status, setStatus] = useState<StatusResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [autoPoll, setAutoPoll] = useState(false);

  const pollUrl = useMemo(
    () => (taskId ? `${apiBase}/export/status/${taskId}` : ""),
    [taskId]
  );

  async function startExport() {
    setError(null);
    setLoading(true);
    try {
      const res = await fetch(`${apiBase}/export/base_info`, { method: "POST" });
      const json = await res.json();
      const newTaskId = json?.data?.task_id || json?.task_id;
      if (!newTaskId) {
        throw new Error("No task_id returned");
      }
      setTaskId(newTaskId);
      setAutoPoll(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  async function fetchStatus() {
    if (!pollUrl) return;
    setError(null);
    try {
      const res = await fetch(pollUrl, { cache: "no-store" });
      const json = await res.json();
      const data = json?.data ?? json;
      setStatus(data);
      if (data?.ready) {
        setAutoPoll(false);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Fetch failed");
    }
  }

  useEffect(() => {
    if (!autoPoll || !pollUrl) return;
    fetchStatus();
    const id = setInterval(fetchStatus, 1000);
    return () => clearInterval(id);
  }, [autoPoll, pollUrl]);

  const progress = status?.progress ?? 0;
  const ready = status?.ready ?? false;

  return (
    <main>
      <section className="header">
        <span className="badge">Async Export • BaseInfo</span>
        <h1 className="title">导出中心</h1>
        <p className="subtitle">
          一键生成 base_info Excel，队列处理，实时进度更新。
        </p>
      </section>

      <section className="panel">
        <div className="row">
          <button className="button" onClick={startExport} disabled={loading}>
            {loading ? "正在提交..." : "开始导出"}
          </button>
          <button
            className="button secondary"
            onClick={fetchStatus}
            disabled={!taskId}
          >
            刷新状态
          </button>
        </div>

        <div className="row">
          <input
            className="input"
            placeholder="粘贴 task_id 查询"
            value={taskId}
            onChange={(event) => setTaskId(event.target.value.trim())}
          />
          <button
            className="button secondary"
            onClick={() => setAutoPoll((prev) => !prev)}
            disabled={!taskId}
          >
            {autoPoll ? "停止轮询" : "开启轮询"}
          </button>
        </div>

        <div className="kv">
          <div>任务 ID</div>
          <div>{taskId || "-"}</div>
        </div>
        <div className="kv">
          <div>状态</div>
          <div>{status?.status || "-"}</div>
        </div>
        <div className="kv">
          <div>消息</div>
          <div>{status?.message || "-"}</div>
        </div>

        <div>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <span>进度</span>
            <span>{progress}%</span>
          </div>
          <div className="progress">
            <span style={{ width: `${progress}%` }} />
          </div>
        </div>

        <div className="row">
          <button
            className="button"
            disabled={!ready}
            onClick={() =>
              window.open(`${apiBase}/export/download/${taskId}`, "_blank")
            }
          >
            下载 Excel
          </button>
          {error ? <span className="notice">错误：{error}</span> : null}
        </div>

        <p className="notice">
          API 地址：{apiBase}（可通过 NEXT_PUBLIC_API_BASE 配置）
        </p>
      </section>
    </main>
  );
}
