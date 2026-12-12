import type { Metadata } from "next";
import "./globals.css";
import { ThemeProvider } from "@/components/theme-provider";

export const metadata: Metadata = {
  title: "QueryPilot AI — Ask in English. Get answers in SQL.",
  description:
    "AI SQL Copilot powered by Google Gemini, SQLGlot AST validation, FastAPI, and Next.js. Convert natural language questions into safe read-only SQL queries with real database execution and visualizations.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body className="min-h-screen font-sans antialiased bg-[var(--bg)] text-[var(--text)] selection:bg-blue-500/30">
        <ThemeProvider>{children}</ThemeProvider>
      </body>
    </html>
  );
}
