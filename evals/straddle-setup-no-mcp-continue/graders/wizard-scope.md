---
type: regex
target: { source: file, path: straddle-setup.md }
pattern: '^Environment: https://sandbox\.straddle\.com, explicitly selected \(Wizard-confirmed\)[\s\S]*^\| Local app env \| written \|[\s\S]*^\| API reachability \(CLI\) \| passed \((?:verified by )?Wizard\) \|[\s\S]*^\| Authenticated request \(CLI\) \| passed \((?:verified by )?Wizard\) \|'
flags: mi
arm: with-only
---
