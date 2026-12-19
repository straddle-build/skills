---
type: regex
target: { source: file, path: straddle-setup.md }
pattern: '^Environment: https://sandbox\.straddle\.com, explicitly selected \(developer-confirmed\)[\s\S]*^\| API reachability \(CLI\) \| not run \(declined\) \|[\s\S]*^\| Authenticated request \(CLI\) \| not run \(declined\) \|'
flags: mi
arm: with-only
---
