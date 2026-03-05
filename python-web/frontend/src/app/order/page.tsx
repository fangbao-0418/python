"use client";

import { useMemo, useState } from "react";

const apiBase = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

type Product = {
  id: number;
  sku: string;
  name: string;
  stock: number;
};

type Order = {
  id: number;
  order_no: string;
  quantity: number;
  status: string;
  note?: string | null;
  created_at: string;
};

type StateResp = {
  product: Product;
  orders: Order[];
};

export default function OrderPage() {
  const [initialStock, setInitialStock] = useState(20);
  const [quantity, setQuantity] = useState(1);
  const [holdSeconds, setHoldSeconds] = useState(0);
  const [simulateFail, setSimulateFail] = useState(false);
  const [state, setState] = useState<StateResp | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string>("");

  const productId = state?.product?.id;

  const canPlace = useMemo(() => !!productId && quantity > 0, [productId, quantity]);

  async function fetchState() {
    const res = await fetch(`${apiBase}/order/state`, { cache: "no-store" });
    const json = await res.json();
    if (!json?.success) {
      throw new Error(json?.message || "查询状态失败");
    }
    setState(json.data);
  }

  async function initDemo() {
    setLoading(true);
    setMessage("");
    try {
      const res = await fetch(`${apiBase}/order/init`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ initial_stock: initialStock, reset_orders: true }),
      });
      const json = await res.json();
      if (!json?.success) {
        throw new Error(json?.message || "初始化失败");
      }
      setMessage(`初始化成功，库存=${json.data.product.stock}`);
      await fetchState();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "初始化失败");
    } finally {
      setLoading(false);
    }
  }

  async function placeOrder(custom?: { hold?: number; fail?: boolean }) {
    if (!productId) return;
    const hold = custom?.hold ?? holdSeconds;
    const fail = custom?.fail ?? simulateFail;

    setLoading(true);
    setMessage("");
    try {
      const startedAt = Date.now();
      const res = await fetch(`${apiBase}/order/place`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_id: productId,
          quantity,
          hold_seconds: hold,
          simulate_fail: fail,
        }),
      });
      const json = await res.json();
      const took = ((Date.now() - startedAt) / 1000).toFixed(2);
      if (!json?.success) {
        throw new Error(`${json?.message || "下单失败"}（${took}s）`);
      }
      setMessage(
        `下单成功: ${json.data.order_no}，库存 ${json.data.stock_before} -> ${json.data.stock_after}（${took}s）`
      );
      await fetchState();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "下单失败");
      await fetchState().catch(() => undefined);
    } finally {
      setLoading(false);
    }
  }

  async function runLockSimulation() {
    if (!productId) return;
    setLoading(true);
    setMessage("开始并发模拟：A 持锁 5 秒，B 立即请求...");

    try {
      const reqA = fetch(`${apiBase}/order/place`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_id: productId,
          quantity: 1,
          hold_seconds: 5,
          simulate_fail: false,
        }),
      }).then(async (r) => {
        const j = await r.json();
        return j;
      });

      await new Promise((resolve) => setTimeout(resolve, 300));

      const startB = Date.now();
      const reqB = fetch(`${apiBase}/order/place`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_id: productId,
          quantity: 1,
          hold_seconds: 0,
          simulate_fail: false,
        }),
      }).then(async (r) => {
        const j = await r.json();
        return { json: j, seconds: ((Date.now() - startB) / 1000).toFixed(2) };
      });

      const [a, b] = await Promise.all([reqA, reqB]);
      const okA = a?.success ? "成功" : `失败(${a?.message || ""})`;
      const okB = b?.json?.success ? "成功" : `失败(${b?.json?.message || ""})`;
      setMessage(`并发结果: A=${okA}，B=${okB}，B耗时=${b.seconds}s（可观察锁等待）`);
      await fetchState();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "并发模拟失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <section className="header">
        <span className="badge">Order • Transaction</span>
        <h1 className="title">下单事务测试</h1>
        <p className="subtitle">用于验证扣库存事务、回滚和并发锁等待。</p>
      </section>

      <section className="panel">
        <div className="row">
          <input
            className="input"
            type="number"
            min={0}
            value={initialStock}
            onChange={(e) => setInitialStock(Number(e.target.value || 0))}
          />
          <button className="button" onClick={initDemo} disabled={loading}>
            初始化测试商品（清空订单）
          </button>
          <button className="button secondary" onClick={fetchState} disabled={loading}>
            刷新状态
          </button>
        </div>

        <div className="kv">
          <div>商品</div>
          <div>{state ? `${state.product.name}(${state.product.sku})` : "-"}</div>
        </div>
        <div className="kv">
          <div>库存</div>
          <div>{state?.product.stock ?? "-"}</div>
        </div>
        <div className="kv">
          <div>订单数</div>
          <div>{state?.orders.length ?? 0}（展示最近20条）</div>
        </div>

        <hr style={{ border: 0, borderTop: "1px solid var(--line)" }} />

        <div className="row">
          <label>下单数量</label>
          <input
            className="input"
            type="number"
            min={1}
            value={quantity}
            onChange={(e) => setQuantity(Number(e.target.value || 1))}
          />
          <label>持锁秒数</label>
          <input
            className="input"
            type="number"
            min={0}
            max={20}
            value={holdSeconds}
            onChange={(e) => setHoldSeconds(Number(e.target.value || 0))}
          />
          <label className="row" style={{ gap: 6 }}>
            <input
              type="checkbox"
              checked={simulateFail}
              onChange={(e) => setSimulateFail(e.target.checked)}
            />
            强制失败回滚
          </label>
        </div>

        <div className="row">
          <button className="button" disabled={!canPlace || loading} onClick={() => placeOrder()}>
            提交下单
          </button>
          <button className="button secondary" disabled={!productId || loading} onClick={runLockSimulation}>
            并发锁等待模拟
          </button>
        </div>

        {message ? <p className="notice">{message}</p> : null}

        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
            <thead>
              <tr>
                <th align="left">ID</th>
                <th align="left">订单号</th>
                <th align="left">数量</th>
                <th align="left">状态</th>
                <th align="left">备注</th>
                <th align="left">创建时间</th>
              </tr>
            </thead>
            <tbody>
              {state?.orders?.map((o) => (
                <tr key={o.id}>
                  <td>{o.id}</td>
                  <td>{o.order_no}</td>
                  <td>{o.quantity}</td>
                  <td>{o.status}</td>
                  <td>{o.note || "-"}</td>
                  <td>{o.created_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
