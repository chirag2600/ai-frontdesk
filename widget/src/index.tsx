/**
 * AI Front Desk Widget
 * Chat widget for local service businesses
 *
 * Usage:
 * <script src="https://host/widget.js" data-client="sparklenest" defer></script>
 */

import React from 'react'
import ReactDOM from 'react-dom/client'

// TODO: Implement Widget component in Phase 4
// - Floating button
// - Chat panel (streaming text)
// - Source links
// - Booking button
// - Lead capture form
// - Shadow DOM isolation

const Widget = () => {
  return <div>AI Front Desk Widget (Phase 4)</div>
}

function initWidget() {
  const script = document.currentScript as HTMLScriptElement
  const clientId = script?.getAttribute('data-client')

  if (!clientId) {
    console.error('AI Front Desk Widget: data-client attribute required')
    return
  }

  // Create container
  const container = document.createElement('div')
  container.id = `ai-frontdesk-widget-${clientId}`
  document.body.appendChild(container)

  // Mount React app
  const root = ReactDOM.createRoot(container)
  root.render(<Widget />)
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initWidget)
} else {
  initWidget()
}

export default Widget
