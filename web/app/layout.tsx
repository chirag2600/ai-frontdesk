import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'SparkleNest Cleaning - Austin, TX',
  description: 'Professional, eco-friendly cleaning services for Austin-area homes and offices',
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
