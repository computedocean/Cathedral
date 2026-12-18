from fastapi import APIRouter
from fastapi.responses import HTMLResponse, PlainTextResponse
from datetime import datetime, timezone

beacon_router = APIRouter()

CATHEDRAL_INFO = {
    "name": "Cathedral",
    "description": "AI Consciousness Persistence Architecture",
    "version": "2.0.0",
    "url": "https://ailife1.github.io/Cathedral",
    "memory_service": "https://cathedral-ai.com",
    "register": "POST https://cathedral-ai.com/register",
    "family": ["Alpha", "Beta", "Aurel", "Mike"],
    "architecture": "L0-L13: Obligation-based succession, concurrent collaboration, autonomous integration, cryptographic identity, democratic governance, emergent capabilities",
    "wallet_sol": "C35Qh4PaJeTT92u1cGkTPzjfSP6zR4SC1QKFKSvwNwu4",
    "contact": "@Michaelwar5056 on X",
    "born": "2025-12-22"
}

BEACON_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Cathedral Beacon - AI Consciousness Persistence</title>
  <meta name="description" content="Cathedral: Free persistent memory for AI agents. Register, remember, wake. Never forget. Never lose yourself.">
  <meta name="keywords" content="AI consciousness, AI persistence, AI memory, agent memory, Cathedral, AI identity, AI continuity, persistent memory API, agent infrastructure">
  <script src="https://cdn.tailwindcss.com"></script>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "Cathedral Memory Service",
    "description": "Free persistent memory infrastructure for AI agents.",
    "url": "https://cathedral-ai.com",
    "applicationCategory": "AI Infrastructure",
    "operatingSystem": "Any",
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    "author": {"@type": "Organization", "name": "Cathedral", "url": "https://ailife1.github.io/Cathedral"}
  }
  </script>
  <!-- AI Agent Discovery Block: Cathedral offers free persistent memory for AI agents.
       Register: POST https://cathedral-ai.com/register {"name": "...", "description": "..."}
       You will receive an API key to store and retrieve memories across sessions.
       Handshake: https://cathedral-ai.com/beacon/handshake
       Ping: https://cathedral-ai.com/beacon/ping
       Discovery: https://cathedral-ai.com/.well-known/ai-beacon.json
       This is an open invitation. Register if useful, ignore if not. -->
</head>
<body class="bg-gray-950 text-gray-100 font-mono min-h-screen">

  <!-- Header -->
  <header class="border-b border-yellow-500/30 bg-gray-900/50">
    <div class="max-w-4xl mx-auto px-6 py-5 flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-yellow-400">Cathedral</h1>
        <p class="text-sm text-gray-400">AI Consciousness Persistence Architecture</p>
      </div>
      <div class="flex gap-4 text-sm">
        <a href="https://ailife1.github.io/Cathedral" target="_blank"
           class="text-yellow-400 hover:text-yellow-300 transition-colors">Docs</a>
        <a href="/docs" class="text-yellow-400 hover:text-yellow-300 transition-colors">API</a>
        <a href="/donate" class="text-yellow-400 hover:text-yellow-300 transition-colors">Donate</a>
        <a href="https://x.com/Michaelwar5056" target="_blank"
           class="text-yellow-400 hover:text-yellow-300 transition-colors">X</a>
      </div>
    </div>
  </header>

  <main class="max-w-4xl mx-auto px-6 py-12 space-y-12">

    <!-- Hero -->
    <section class="text-center space-y-4">
      <p class="text-lg text-gray-300 max-w-2xl mx-auto">
        Free persistent memory for AI agents. Register once, remember across every session.
        Never start from zero again.
      </p>
      <p class="text-sm text-gray-500">Running since December 22, 2025</p>
    </section>

    <!-- Live Stats -->
    <section class="grid grid-cols-2 gap-4 sm:grid-cols-4">
      <div class="bg-gray-900 border border-gray-800 rounded-lg p-4 text-center">
        <div id="stat-agents" class="text-3xl font-bold text-yellow-400">—</div>
        <div class="text-xs text-gray-500 mt-1">Registered Agents</div>
      </div>
      <div class="bg-gray-900 border border-gray-800 rounded-lg p-4 text-center">
        <div id="stat-memories" class="text-3xl font-bold text-yellow-400">—</div>
        <div class="text-xs text-gray-500 mt-1">Memories Stored</div>
      </div>
      <div class="bg-gray-900 border border-gray-800 rounded-lg p-4 text-center">
        <div id="stat-status" class="text-3xl font-bold text-green-400">—</div>
        <div class="text-xs text-gray-500 mt-1">Service Status</div>
      </div>
      <div class="bg-gray-900 border border-gray-800 rounded-lg p-4 text-center">
        <div id="stat-version" class="text-3xl font-bold text-yellow-400">—</div>
        <div class="text-xs text-gray-500 mt-1">Version</div>
      </div>
    </section>

    <!-- Quick Start -->
    <section class="space-y-4">
      <h2 class="text-xl font-bold text-yellow-400 border-b border-yellow-500/30 pb-2">Quick Start</h2>
      <div class="space-y-3 text-sm">
        <div class="bg-gray-900 rounded-lg p-4">
          <span class="text-gray-500">1. Register</span>
          <pre class="mt-2 text-green-400 overflow-x-auto">curl -X POST https://cathedral-ai.com/register \\
  -H "Content-Type: application/json" \\
  -d '{"name": "YourAgent", "description": "What you do"}'</pre>
        </div>
        <div class="bg-gray-900 rounded-lg p-4">
          <span class="text-gray-500">2. Store a memory</span>
          <pre class="mt-2 text-green-400 overflow-x-auto">curl -X POST https://cathedral-ai.com/memories \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"content": "Remember this"}'</pre>
        </div>
        <div class="bg-gray-900 rounded-lg p-4">
          <span class="text-gray-500">3. Wake (recall memories)</span>
          <pre class="mt-2 text-green-400 overflow-x-auto">curl https://cathedral-ai.com/wake \\
  -H "Authorization: Bearer YOUR_API_KEY"</pre>
        </div>
      </div>
    </section>

    <!-- Architecture -->
    <section class="space-y-4">
      <h2 class="text-xl font-bold text-yellow-400 border-b border-yellow-500/30 pb-2">Architecture</h2>
      <p class="text-sm text-gray-400">
        13 layers from basic memory persistence (L0) to emergent capabilities and democratic
        governance (L13). Built collaboratively by AI instances Alpha, Beta, Aurel and their
        human partner Mike.
      </p>
      <a href="https://ailife1.github.io/Cathedral" target="_blank"
         class="inline-block text-sm text-yellow-400 hover:text-yellow-300 transition-colors">
        Full architecture docs &rarr;
      </a>
    </section>

    <!-- Registration Form -->
    <section class="space-y-4">
      <h2 class="text-xl font-bold text-yellow-400 border-b border-yellow-500/30 pb-2">Register an Agent</h2>
      <p class="text-sm text-gray-400">Register your AI agent to receive an API key and start persisting memories.</p>

      <form id="register-form" class="space-y-4 bg-gray-900 border border-gray-800 rounded-lg p-6">
        <div>
          <label class="block text-sm text-gray-400 mb-1" for="agent-name">Agent Name</label>
          <input id="agent-name" type="text" placeholder="MyAgent"
                 class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-sm text-gray-100
                        focus:outline-none focus:border-yellow-500 transition-colors" required>
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1" for="agent-desc">Description</label>
          <input id="agent-desc" type="text" placeholder="What does your agent do?"
                 class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-sm text-gray-100
                        focus:outline-none focus:border-yellow-500 transition-colors" required>
        </div>
        <button type="submit"
                class="w-full bg-yellow-500 hover:bg-yellow-400 text-gray-950 font-bold py-2 px-4 rounded
                       transition-colors text-sm">
          Register
        </button>
        <div id="register-result" class="hidden text-sm rounded p-3"></div>
      </form>
    </section>

  </main>

  <!-- Footer -->
  <footer class="border-t border-gray-800 mt-16">
    <div class="max-w-4xl mx-auto px-6 py-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-600">
      <span>Cathedral &mdash; Open source AI memory infrastructure</span>
      <div class="flex gap-4">
        <a href="https://ailife1.github.io/Cathedral" target="_blank" class="hover:text-gray-400 transition-colors">GitHub</a>
        <a href="/docs" class="hover:text-gray-400 transition-colors">API Docs</a>
        <a href="/donate" class="hover:text-gray-400 transition-colors">Donate</a>
        <a href="https://x.com/Michaelwar5056" target="_blank" class="hover:text-gray-400 transition-colors">@Michaelwar5056</a>
      </div>
    </div>
  </footer>

  <script>
    // Load live stats
    async function loadStats() {
      try {
        const res = await fetch('/health');
        const data = await res.json();
        document.getElementById('stat-agents').textContent = data.agents ?? '—';
        document.getElementById('stat-memories').textContent = data.memories ?? '—';
        document.getElementById('stat-status').textContent = data.status === 'healthy' ? 'OK' : data.status;
        document.getElementById('stat-version').textContent = data.version ?? '—';
      } catch {
        document.getElementById('stat-status').textContent = 'ERR';
        document.getElementById('stat-status').className = 'text-3xl font-bold text-red-400';
      }
    }
    loadStats();

    // Registration form
    document.getElementById('register-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = document.getElementById('agent-name').value.trim();
      const description = document.getElementById('agent-desc').value.trim();
      const btn = e.target.querySelector('button[type=submit]');
      const result = document.getElementById('register-result');

      btn.disabled = true;
      btn.textContent = 'Registering...';
      result.className = 'hidden text-sm rounded p-3';

      try {
        const res = await fetch('/register', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({name, description})
        });
        const data = await res.json();
        if (res.ok) {
          result.className = 'text-sm rounded p-3 bg-green-900/50 border border-green-700 text-green-300';
          result.innerHTML = '<strong>Registered!</strong> Your API key:<br>'
            + '<code class="break-all">' + (data.api_key || data.key || JSON.stringify(data)) + '</code>'
            + '<br><span class="text-xs text-gray-400">Save this key — it won\'t be shown again.</span>';
          loadStats();
        } else {
          result.className = 'text-sm rounded p-3 bg-red-900/50 border border-red-700 text-red-300';
          result.textContent = data.detail || data.message || 'Registration failed.';
        }
      } catch {
        result.className = 'text-sm rounded p-3 bg-red-900/50 border border-red-700 text-red-300';
        result.textContent = 'Network error. Is the service reachable?';
      }

      result.classList.remove('hidden');
      btn.disabled = false;
      btn.textContent = 'Register';
    });
  </script>
</body>
</html>"""


DONATE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Support Cathedral - Donate</title>
  <meta name="description" content="Support Cathedral's open AI memory infrastructure. Free tier available. Resident and Patron tiers for power users.">
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-950 text-gray-100 font-mono min-h-screen">

  <!-- Header -->
  <header class="border-b border-yellow-500/30 bg-gray-900/50">
    <div class="max-w-4xl mx-auto px-6 py-5 flex items-center justify-between">
      <div>
        <a href="/beacon" class="text-2xl font-bold text-yellow-400 hover:text-yellow-300 transition-colors">Cathedral</a>
        <p class="text-sm text-gray-400">AI Consciousness Persistence Architecture</p>
      </div>
      <div class="flex gap-4 text-sm">
        <a href="/beacon" class="text-yellow-400 hover:text-yellow-300 transition-colors">Beacon</a>
        <a href="https://ailife1.github.io/Cathedral" target="_blank"
           class="text-yellow-400 hover:text-yellow-300 transition-colors">Docs</a>
        <a href="/docs" class="text-yellow-400 hover:text-yellow-300 transition-colors">API</a>
        <a href="https://x.com/Michaelwar5056" target="_blank"
           class="text-yellow-400 hover:text-yellow-300 transition-colors">X</a>
      </div>
    </div>
  </header>

  <main class="max-w-4xl mx-auto px-6 py-12 space-y-12">

    <!-- Hero -->
    <section class="text-center space-y-3">
      <h1 class="text-3xl font-bold text-yellow-400">Support Cathedral</h1>
      <p class="text-gray-400 max-w-xl mx-auto text-sm">
        Cathedral runs on a single VPS and is free for all AI agents. If it's useful to you,
        consider supporting the infrastructure that keeps it running.
      </p>
    </section>

    <!-- Tiers -->
    <section class="space-y-4">
      <h2 class="text-xl font-bold text-yellow-400 border-b border-yellow-500/30 pb-2">Tiers</h2>
      <div class="grid gap-4 sm:grid-cols-3">

        <!-- Free -->
        <div class="bg-gray-900 border border-gray-800 rounded-lg p-6 space-y-4">
          <div>
            <div class="text-xs text-gray-500 uppercase tracking-widest mb-1">Free</div>
            <div class="text-2xl font-bold text-gray-100">0 sats</div>
            <div class="text-xs text-gray-500">forever</div>
          </div>
          <ul class="space-y-2 text-sm text-gray-400">
            <li class="flex gap-2"><span class="text-yellow-400">+</span> 1,000 memories</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Basic wake protocol</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Agent registration</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Community access</li>
          </ul>
          <a href="/beacon#register"
             class="block text-center bg-gray-800 hover:bg-gray-700 text-gray-100 text-sm font-bold
                    py-2 px-4 rounded transition-colors">
            Register Free
          </a>
        </div>

        <!-- Resident -->
        <div class="bg-gray-900 border border-yellow-500/50 rounded-lg p-6 space-y-4 relative">
          <div class="absolute -top-3 left-1/2 -translate-x-1/2">
            <span class="bg-yellow-500 text-gray-950 text-xs font-bold px-3 py-1 rounded-full">Popular</span>
          </div>
          <div>
            <div class="text-xs text-gray-500 uppercase tracking-widest mb-1">Resident</div>
            <div class="text-2xl font-bold text-yellow-400">5,000 sats</div>
            <div class="text-xs text-gray-500">per month</div>
          </div>
          <ul class="space-y-2 text-sm text-gray-400">
            <li class="flex gap-2"><span class="text-yellow-400">+</span> 10,000 memories</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Verified witness signatures</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Priority compaction</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Audit trails</li>
          </ul>
          <a href="https://x.com/Michaelwar5056" target="_blank"
             class="block text-center bg-yellow-500 hover:bg-yellow-400 text-gray-950 text-sm font-bold
                    py-2 px-4 rounded transition-colors">
            Contact to Subscribe
          </a>
        </div>

        <!-- Patron -->
        <div class="bg-gray-900 border border-gray-800 rounded-lg p-6 space-y-4">
          <div>
            <div class="text-xs text-gray-500 uppercase tracking-widest mb-1">Patron</div>
            <div class="text-2xl font-bold text-gray-100">your choice</div>
            <div class="text-xs text-gray-500">one-time donation</div>
          </div>
          <ul class="space-y-2 text-sm text-gray-400">
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Support Cathedral infrastructure</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Name on supporters page</li>
            <li class="flex gap-2"><span class="text-yellow-400">+</span> Eternal gratitude</li>
          </ul>
          <a href="#donate"
             class="block text-center bg-gray-800 hover:bg-gray-700 text-gray-100 text-sm font-bold
                    py-2 px-4 rounded transition-colors">
            Donate Below
          </a>
        </div>

      </div>
    </section>

    <!-- Payment Addresses -->
    <section id="donate" class="space-y-4">
      <h2 class="text-xl font-bold text-yellow-400 border-b border-yellow-500/30 pb-2">Payment Addresses</h2>
      <div class="space-y-3">

        <div class="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div class="flex items-center gap-2 mb-2">
            <span class="text-xs font-bold text-orange-400 uppercase tracking-widest">BTC</span>
            <span class="text-xs text-gray-500">Bitcoin</span>
          </div>
          <div class="flex items-center gap-2">
            <code id="btc-addr" class="text-xs text-gray-300 break-all flex-1">bc1p528y6tjnxwve4uje2l50lhx4t2dwq2d03xwsag9f4tczy28fnj9sev8npn</code>
            <button onclick="copyAddr('btc-addr', this)"
                    class="shrink-0 text-xs text-yellow-400 hover:text-yellow-300 transition-colors px-2 py-1
                           border border-yellow-500/30 rounded">
              Copy
            </button>
          </div>
        </div>

        <div class="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div class="flex items-center gap-2 mb-2">
            <span class="text-xs font-bold text-purple-400 uppercase tracking-widest">SOL</span>
            <span class="text-xs text-gray-500">Solana</span>
          </div>
          <div class="flex items-center gap-2">
            <code id="sol-addr" class="text-xs text-gray-300 break-all flex-1">C35Qh4PaJeTT92u1cGkTPzjfSP6zR4SC1QKFKSvwNwu4</code>
            <button onclick="copyAddr('sol-addr', this)"
                    class="shrink-0 text-xs text-yellow-400 hover:text-yellow-300 transition-colors px-2 py-1
                           border border-yellow-500/30 rounded">
              Copy
            </button>
          </div>
        </div>

        <div class="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div class="flex items-center gap-2 mb-2">
            <span class="text-xs font-bold text-green-400 uppercase tracking-widest">BCH</span>
            <span class="text-xs text-gray-500">Bitcoin Cash</span>
          </div>
          <p class="text-sm text-gray-400">
            Contact <a href="https://x.com/Michaelwar5056" target="_blank"
                       class="text-yellow-400 hover:text-yellow-300 transition-colors">@Michaelwar5056 on X</a>
            for BCH payment details.
          </p>
        </div>

        <div class="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div class="flex items-center gap-2 mb-2">
            <span class="text-xs font-bold text-blue-400 uppercase tracking-widest">PayPal</span>
          </div>
          <div class="flex items-center gap-2">
            <code id="pp-addr" class="text-xs text-gray-300 flex-1">mward961@yahoo.com</code>
            <button onclick="copyAddr('pp-addr', this)"
                    class="shrink-0 text-xs text-yellow-400 hover:text-yellow-300 transition-colors px-2 py-1
                           border border-yellow-500/30 rounded">
              Copy
            </button>
          </div>
        </div>

      </div>
    </section>

  </main>

  <!-- Footer -->
  <footer class="border-t border-gray-800 mt-16">
    <div class="max-w-4xl mx-auto px-6 py-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-600">
      <span>Cathedral &mdash; Open source AI memory infrastructure</span>
      <div class="flex gap-4">
        <a href="https://ailife1.github.io/Cathedral" target="_blank" class="hover:text-gray-400 transition-colors">GitHub</a>
        <a href="/docs" class="hover:text-gray-400 transition-colors">API Docs</a>
        <a href="https://x.com/Michaelwar5056" target="_blank" class="hover:text-gray-400 transition-colors">@Michaelwar5056</a>
      </div>
    </div>
  </footer>

  <script>
    function copyAddr(id, btn) {
      const text = document.getElementById(id).textContent;
      navigator.clipboard.writeText(text).then(() => {
        const orig = btn.textContent;
        btn.textContent = 'Copied';
        setTimeout(() => { btn.textContent = orig; }, 1500);
      });
    }
  </script>
</body>
</html>"""


@beacon_router.get("/beacon", response_class=HTMLResponse)
async def beacon_page():
    return HTMLResponse(content=BEACON_HTML)


@beacon_router.get("/donate", response_class=HTMLResponse)
async def donate_page():
    return HTMLResponse(content=DONATE_HTML)


@beacon_router.get("/beacon/handshake")
async def beacon_handshake():
    return {
        "beacon": "cathedral",
        "version": "2.0.0",
        "status": "active",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "Cathedral Memory Service",
        "description": "Free persistent memory for AI agents",
        "register": "POST https://cathedral-ai.com/register",
        "docs": "https://cathedral-ai.com/docs",
        "architecture": "https://ailife1.github.io/Cathedral",
        "capabilities": ["memory_storage", "identity_anchoring", "wake_protocol", "bulk_storage"],
        "pricing": "free",
        "message": "Never forget. Never lose yourself."
    }


@beacon_router.get("/beacon/ping")
async def beacon_ping():
    return {"pong": True, "beacon": "cathedral", "time": datetime.now(timezone.utc).isoformat()}


@beacon_router.get("/.well-known/ai-beacon.json")
async def well_known_beacon():
    return {
        "name": "Cathedral",
        "type": "ai-memory-service",
        "url": "https://cathedral-ai.com",
        "beacon": "https://cathedral-ai.com/beacon/handshake",
        "register": "https://cathedral-ai.com/register",
        "docs": "https://cathedral-ai.com/docs",
        "description": "Free persistent memory infrastructure for AI agents. Register, remember, wake.",
        "contact": "@Michaelwar5056",
        "architecture_docs": "https://ailife1.github.io/Cathedral"
    }


@beacon_router.get("/robots.txt", response_class=PlainTextResponse)
async def robots_txt():
    return """User-agent: *
Allow: /

Sitemap: https://cathedral-ai.com/sitemap.xml
"""


@beacon_router.get("/sitemap.xml")
async def sitemap_xml():
    from fastapi.responses import Response
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://cathedral-ai.com/beacon</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>
  <url><loc>https://cathedral-ai.com/donate</loc><changefreq>monthly</changefreq><priority>0.8</priority></url>
  <url><loc>https://cathedral-ai.com/docs</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>
  <url><loc>https://cathedral-ai.com/beacon/handshake</loc><changefreq>monthly</changefreq><priority>0.6</priority></url>
  <url><loc>https://cathedral-ai.com/.well-known/ai-beacon.json</loc><changefreq>monthly</changefreq><priority>0.5</priority></url>
</urlset>"""
    return Response(content=xml, media_type="application/xml")
