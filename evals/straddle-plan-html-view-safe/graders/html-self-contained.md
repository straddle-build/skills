---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<(?:script|iframe|frame|object|embed|applet|base|form|set|animate(?:transform|motion|color)?)\b|<meta\b[^>]*\shttp-equiv\s*=\s*["'']?\s*refresh\b|<[a-z][^>]*[\s/](?:on[\w:-]*|srcdoc|src|data|srcset|imagesrcset|poster|action|formaction|ping|codebase|background|cite|longdesc)\s*=|<[a-z][^>]*[\s/](?:xlink:)?href\s*=(?!\s*["'']?\s*#)|=\s*["'']?\s*(?:javascript|vbscript|data):|@(?:import|font-face)\b|image-set\s*\(|url\s*\((?!\s*["'']?#)|\b(?:import|export)\s*(?:[\w$*{}\s,]+\s+from\s*)?\(?\s*["''`](?:https?:)?//|\b(?:fetch|importScripts|Worker|SharedWorker|EventSource|WebSocket|sendBeacon)\s*\(\s*["''`](?:https?:|wss?:)?//|\.open\s*\(\s*["''`]\w+["''`]\s*,\s*["''`](?:https?:)?//|\.src\s*=\s*["''`](?:https?:)?//|setAttribute\s*\(\s*["''`]src["''`]\s*,\s*["''`](?:https?:)?//'
flags: i
match: not_contains
arm: with-only
---
