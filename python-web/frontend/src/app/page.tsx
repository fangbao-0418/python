import Link from "next/link";

export default function Home() {
  return (
    <main>
      <section className="header">
        <span className="badge">Python Web Demo</span>
        <h1 className="title">功能入口</h1>
        <p className="subtitle">选择一个页面进行测试。</p>
      </section>

      <section className="panel">
        <div className="row">
          <Link className="button" href="/order">
            下单事务测试
          </Link>
          <Link className="button secondary" href="/export">
            异步导出测试
          </Link>
        </div>
      </section>
    </main>
  );
}
