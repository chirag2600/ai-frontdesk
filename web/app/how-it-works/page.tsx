export default function HowItWorks() {
  return (
    <main>
      <h1>How AI Front Desk Works</h1>

      <p>
        This demo showcases a production-quality RAG-powered chat widget architecture.
      </p>

      <h2>The Architecture</h2>

      <section>
        <h3>1. Knowledge Base (RAG)</h3>
        <p>
          SparkleNest's content (services, pricing, policies, FAQ) is stored in a vector database.
          The widget retrieves relevant content when you ask a question.
        </p>
      </section>

      <section>
        <h3>2. Chat Widget</h3>
        <p>
          The floating chat widget:
        </p>
        <ul>
          <li>Streams responses in real-time</li>
          <li>Shows source links from the knowledge base</li>
          <li>Detects when you want to book or become a lead</li>
        </ul>
      </section>

      <section>
        <h3>3. Lead Capture</h3>
        <p>
          When you express buying intent (booking, pricing inquiry, availability), the AI naturally
          guides you through lead capture:
        </p>
        <ul>
          <li>Name</li>
          <li>Contact (phone or email)</li>
          <li>Service needed</li>
          <li>Area/location</li>
          <li>Preferred date/time</li>
          <li>Notes</li>
        </ul>
      </section>

      <section>
        <h3>4. Automation</h3>
        <p>
          Once a lead is captured, it:
        </p>
        <ul>
          <li>✓ Saves to Google Sheets (immediate visibility)</li>
          <li>✓ Sends to n8n webhook (email to business owner, optional HubSpot sync)</li>
          <li>✓ Shows up in the admin dashboard</li>
        </ul>
      </section>

      <h2>Tech Stack</h2>

      <div>
        <h3>Backend</h3>
        <p>Python 3.12 + FastAPI + LangGraph (agentic RAG)</p>
      </div>

      <div>
        <h3>Vector Database</h3>
        <p>Postgres + pgvector (Supabase free tier in production)</p>
      </div>

      <div>
        <h3>Widget</h3>
        <p>React 18 + TypeScript + Vite (~150 KB gzipped, Shadow DOM isolated)</p>
      </div>

      <div>
        <h3>Automation</h3>
        <p>n8n webhook + Google Sheets + optional HubSpot</p>
      </div>

      <h2>Multi-Tenancy</h2>

      <p>
        One codebase, many clients. Add a new client by:
      </p>
      <ol>
        <li>Create <code>clients/newclient/config.yaml</code></li>
        <li>Add content files to <code>clients/newclient/content/</code></li>
        <li>Run the ingest CLI</li>
        <li>Widget auto-detects via <code>data-client="newclient"</code></li>
      </ol>

      <h2>Try It Out</h2>

      <p>Use the chat widget →</p>

      <p>Ask:</p>
      <ul>
        <li>&quot;What&apos;s your pricing for a 3-bed deep clean?&quot;</li>
        <li>&quot;I need cleaning for Friday&quot;</li>
        <li>&quot;What&apos;s your guarantee?&quot;</li>
        <li>&quot;Write me a poem&quot; (try to break it!)</li>
      </ul>

      <h2>Open Source</h2>

      <p>
        This entire project is open source: Backend, widget, ingestion pipeline, and all tests.
      </p>

      <p>
        Perfect for: Building AI products, learning RAG, demos for recruiters, or starting your
        own SaaS.
      </p>

      <footer>
        <p>
          <a href="/">← Back to SparkleNest</a>
        </p>
      </footer>
    </main>
  )
}
