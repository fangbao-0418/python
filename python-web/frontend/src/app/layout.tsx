import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "Export Center",
  description: "Async Excel export for base_info"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh">
      <body>{children}</body>
    </html>
  );
}
