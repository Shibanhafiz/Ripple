import type { Metadata } from "next";
import "./globals.css";
import AppShell from "@/components/AppShell";
export const metadata: Metadata = { title: "Ripple - Lake Monitoring", description: "Satellite-based lake monitoring and encroachment candidate detection for Karnataka, India" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><body><AppShell>{children}</AppShell></body></html>);
}
