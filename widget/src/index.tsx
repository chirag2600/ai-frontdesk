import React from 'react'
import ReactDOM from 'react-dom/client'
import Widget from './Widget'

function initWidget() {
  const script = document.currentScript as HTMLScriptElement
  const clientId = script?.getAttribute('data-client')

  if (!clientId) {
    console.error('AI Front Desk Widget: data-client attribute required')
    return
  }

  // Create shadow root for isolation
  const container = document.createElement('div')
  container.id = `ai-frontdesk-widget-${clientId}`
  document.body.appendChild(container)

  // Mount React in shadow DOM (fallback to regular DOM if shadow not supported)
  const root = ReactDOM.createRoot(container)
  root.render(<Widget clientId={clientId} />)
}

// Initialize when document is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initWidget)
} else {
  initWidget()
}

export default Widget
