export default function Home() {
  return (
    <main>
      <header>
        <h1>SparkleNest Cleaning</h1>
        <p>Professional, eco-friendly cleaning services for Austin-area homes and offices</p>
      </header>

      <section>
        <h2>Why SparkleNest?</h2>
        <ul>
          <li>Professional & Trusted — Fully licensed and insured, serving Austin since 2015</li>
          <li>Eco-Friendly — Non-toxic, biodegradable products safe for families and pets</li>
          <li>Flexible Scheduling — Book online anytime, same-day availability in most cases</li>
          <li>100% Satisfaction Guarantee — Not happy? We'll re-clean for free</li>
        </ul>
      </section>

      <section>
        <h2>Our Services</h2>
        <ul>
          <li>Standard Cleaning — Weekly, bi-weekly, or monthly maintenance</li>
          <li>Deep Cleaning — Top-to-bottom thorough cleaning ($280–$650)</li>
          <li>Move-In / Move-Out — Perfect for rentals and new homes</li>
          <li>Office Cleaning — Commercial spaces, $200–$700/month</li>
        </ul>
      </section>

      <section>
        <h2>Pricing</h2>
        <p>
          <strong>Standard Cleaning (recurring):</strong>
          <br />
          1-bed weekly: $150 | 2-bed weekly: $200 | 3-bed weekly: $250
        </p>
        <p>
          <strong>Deep Cleaning (one-time):</strong>
          <br />
          1-bed: $280 | 2-bed: $380 | 3-bed: $480
        </p>
        <p>
          <strong>Office Cleaning:</strong>
          <br />
          Up to 500 sq ft: $200/month | 500–1000 sq ft: $300/month
        </p>
      </section>

      <section>
        <h2>Questions?</h2>
        <p>Use the chat widget in the bottom-right corner to ask anything.</p>
        <p>Or call us: <strong>(512) 555-0123</strong></p>
        <p>Hours: Mon–Fri 9am–6pm, Sat 10am–4pm, Closed Sun</p>
        <a href="https://cal.com/sparklenest" className="cta-button" target="_blank" rel="noopener noreferrer">
          📅 Book Now on Cal.com
        </a>
      </section>

      <section>
        <h2>Learn How It Works</h2>
        <p>Curious about our AI-powered assistant and architecture?</p>
        <a href="/how-it-works" className="cta-button">
          🏗️ See Architecture & Tech Stack
        </a>
      </section>

      <footer>
        <p>SparkleNest Cleaning © 2024. Chat powered by AI Front Desk.</p>
        <p>
          <a href="/how-it-works">How It Works</a>
        </p>
      </footer>
    </main>
  )
}
