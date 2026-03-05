import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "Python Web Demo",
  description: "Order transaction and async export demo",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh">
      <body>{children}</body>
    </html>
  );
}
