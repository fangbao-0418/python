import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "CopilotKit + CrewAI Agent",
  description: "FastAPI CopilotKit Agent Frontend"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
