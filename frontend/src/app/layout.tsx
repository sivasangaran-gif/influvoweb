import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import "./globals.css";

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
  weight: ["400", "500", "700", "800", "900"],
});

export const metadata: Metadata = {
  title: "INFLUVO - Discover Tomorrow's Trends Today",
  description: "Influvo is an AI-powered content intelligence platform that helps creators discover emerging trends, compute opportunity scores, and generate ready-to-post content.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${outfit.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col font-sans bg-zinc-50">
        {children}
      </body>
    </html>
  );
}
