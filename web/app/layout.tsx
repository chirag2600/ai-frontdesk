import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'SparkleNest Cleaning - Austin, TX',
  description: 'Professional, eco-friendly cleaning services for Austin-area homes and offices. Chat with our AI assistant for instant answers.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <head>
        <script
          src="http://localhost:8000/widget.js"
          data-client="sparklenest"
          defer
        ></script>
      </head>
      <body>{children}</body>
    </html>
  )
}
