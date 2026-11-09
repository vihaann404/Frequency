import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Frequency — Your fandom. Your universe.",
  description: "Discover your favourite characters across anime, television, and cinema. Build your own crossover lists and rank your universe.",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
