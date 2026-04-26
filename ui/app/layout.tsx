import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Food Security Early-Warning",
  description: "Country-month risk gauge with signal breakdown and change-points.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
