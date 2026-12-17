#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  accessSync, closeSync, constants, lstatSync, mkdtempSync, openSync, readFileSync, readlinkSync, rmSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, isAbsolute, join, relative } from 'node:path';

// The working directory is the app under review, so a `git` it holds must never run. Windows looks in the working
// directory before PATH unless this process, not only the child, has NoDefaultCurrentDirectoryInExePath set. Empty
// and relative PATH entries, entries inside the app, and `node_modules/.bin` directories are the app's code too.
const win = process.platform === 'win32';
const appBin = new RegExp(String.raw`(^|[\\/])node_modules[\\/]\.bin([\\/]|$)`, win ? 'i' : '');
function outsideApp(entry) {
  const dir = win ? entry.replace(/^"(.*)"$/, '$1') : entry;
  if (!isAbsolute(dir) || appBin.test(dir)) return false;
  const rel = relative(process.cwd(), dir);
  return isAbsolute(rel) || rel.split(/[\\/]/)[0] === '..';
}
if (process.env.PATH !== undefined) process.env.PATH = process.env.PATH.split(delimiter).filter(outsideApp).join(delimiter);
if (win) process.env.NoDefaultCurrentDirectoryInExePath = '1';

const gitFlags = ['--no-pager', '-c', 'core.fsmonitor=false', '-c', 'core.untrackedCache=false', '-c', 'core.hooksPath=/dev/null'];
const utf8 = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true });

function git(args, { input, env, error, optional = false } = {}) {
  const result = spawnSync('git', [...gitFlags, ...args], { input, env, maxBuffer: 64 * 1024 * 1024, timeout: 60_000 });
  if (result.error) throw result.error;
  if (optional && result.status === 1) return '';
  if (result.status !== 0) throw new Error(error ?? `git ${args[0]} failed: ${result.stderr.toString().trim()}`);
  return utf8.decode(result.stdout).replace(/\n$/, '');
}

const skippedDirs = new Set([
  '.git', 'node_modules', '.straddle-wizard', 'dist', 'build', '.next', 'vendor', 'target', '.venv', 'venv',
  '__pycache__', 'bin', 'obj', 'coverage', '.turbo', '.cache', '.direnv', '.pnpm-store', '.yarn',
]);

function sensitive(name) {
  return name.startsWith('.env') || /\.(pem|key|p12|pfx|jks|keystore|crt|cer|der)$/i.test(name) ||
    /^id_(rsa|dsa|ecdsa|ed25519)/.test(name) || /^\.(npmrc|pypirc|netrc|git-credentials|aws|ssh|gnupg|docker|kube|config|straddle.*)$/.test(name) ||
    /secret|credential|\.tfvars$/i.test(name);
}

function stat(path) {
  try {
    return lstatSync(path, { throwIfNoEntry: false });
  } catch (error) {
    // A parent that is now a file means the path is gone, as when a tracked directory is replaced by a file.
    if (error.code === 'ENOTDIR') return undefined;
    throw error;
  }
}

function exclusions() {
  const file = '.straddle-wizard/payment-review-exclude';
  const dir = stat('.straddle-wizard');
  if (!dir) return [];
  if (!dir.isDirectory()) throw new Error(`${file} isn't a regular file`);
  const info = stat(file);
  if (!info) return [];
  if (!info.isFile()) throw new Error(`${file} isn't a regular file`);
  const fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW);
  try {
    const text = utf8.decode(readFileSync(fd));
    if (text.includes('\r')) throw new Error(`${file} has a carriage return`);
    return text.split('\n').filter(Boolean).map((source) => new RegExp(source));
  } catch (error) {
    if (error instanceof SyntaxError) throw new Error(`invalid pattern in ${file}`);
    throw error;
  } finally {
    closeSync(fd);
  }
}

function excluded(path, patterns, snapshotMarkers) {
  if (path === 'straddle-payment-review.md' || path === 'straddle-go-live-report.md') return true;
  const parts = path.split('/');
  let onDisk = true;
  let prefix = '';
  for (const [i, name] of parts.entries()) {
    prefix = prefix ? `${prefix}/${name}` : name;
    if (sensitive(name) || patterns.some((re) => re.test(prefix))) return true;
    if (i === parts.length - 1) break;
    if (skippedDirs.has(name)) return true;
    // Git still lists indexed children after a parent becomes a symlink. Never inspect files through it.
    if (onDisk) {
      const parent = stat(prefix);
      if (!snapshotMarkers && parent?.isSymbolicLink()) return true;
      onDisk = parent?.isDirectory();
    }
    if (name === 'env') {
      const marker = `${prefix}/pyvenv.cfg`;
      if (snapshotMarkers?.has(marker) || (onDisk && stat(marker)?.isFile())) return true;
    }
  }
  return false;
}

function validate(path) {
  if (/^"|[\r\n\0]/.test(path)) throw new Error(`unsupported path: ${path}`);
}

function workingTree(prefix, patterns, write) {
  const entries = git(['ls-files', '-t', '--stage', '-z', '--cached', '--others', '--exclude-standard']);
  const regular = new Map();
  const links = new Set();
  for (const entry of entries.split('\0')) {
    if (!entry) continue;
    const untracked = entry.startsWith('? ');
    const path = entry.slice(untracked ? 2 : entry.indexOf('\t') + 1);
    const gitlink = !untracked && entry.startsWith('160000 ', 2);
    if (excluded(gitlink ? `${path}/` : path, patterns)) continue;
    validate(path);
    validate(prefix + path);
    if (gitlink || path.endsWith('/')) throw new Error(`submodule or nested repository at ${path} isn't supported`);
    const info = stat(path);
    if (!info) continue;
    if (info.isDirectory()) {
      if (excluded(`${path}/`, patterns)) continue;
      throw new Error(`submodule or nested repository at ${path} isn't supported`);
    }
    if (info.isSymbolicLink()) {
      links.add(path);
      continue;
    }
    if (!info.isFile()) throw new Error(`cannot read ${path}`);
    try {
      accessSync(path, constants.R_OK);
    } catch {
      throw new Error(`cannot read ${path}`);
    }
    regular.set(path, process.platform !== 'win32' && (info.mode & 0o100) ? '100755' : '100644');
  }

  const hash = ['hash-object', ...(write ? ['-w'] : []), '--no-filters'];
  const records = new Map();
  if (regular.size) {
    // --stdin-paths reads from the repository root, but the snapshot is rooted at the selected directory.
    const input = Array.from(regular.keys(), (path) => `${prefix}${path}\n`).join('');
    const blobs = git([...hash, '--stdin-paths'], { input }).split('\n');
    if (blobs.length !== regular.size) throw new Error('could not hash every file');
    let i = 0;
    for (const [path, mode] of regular) records.set(path, `${mode} ${blobs[i++]}`);
  }
  for (const path of links) {
    const input = readlinkSync(path, { encoding: 'buffer' });
    records.set(path, `120000 ${git([...hash, '--stdin'], { input })}`);
  }
  return records;
}

function snapshot(records) {
  const tmp = mkdtempSync(join(tmpdir(), 'straddle-review-'));
  try {
    const env = { ...process.env, GIT_INDEX_FILE: join(tmp, 'index') };
    const input = Array.from(records, ([path, meta]) => `${meta}\t${path}\0`).join('');
    git(['update-index', '--add', '-z', '--index-info'], { env, input });
    const tree = git(['write-tree'], { env });
    const head = git(['rev-parse', '--verify', '--quiet', 'HEAD'], { optional: true });
    return git(['commit-tree', '--no-gpg-sign', tree, ...(head ? ['-p', head] : []), '-m', 'straddle wizard session start']);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

function snapshotTree(ref, patterns) {
  const commit = git(['rev-parse', '--verify', '--quiet', '--end-of-options', `${ref}^{commit}`], {
    error: `snapshot ${ref} is not a commit`,
  });
  const tree = new Map();
  const markers = new Set();
  for (const entry of git(['ls-tree', '-r', '-z', '--full-tree', commit]).split('\0')) {
    if (!entry) continue;
    const tab = entry.indexOf('\t');
    const [mode, , blob] = entry.slice(0, tab).split(' ');
    const path = entry.slice(tab + 1);
    if ((mode === '100644' || mode === '100755') && path.endsWith('env/pyvenv.cfg')) markers.add(path);
    tree.set(path, `${mode} ${blob}`);
  }
  for (const [path, meta] of tree) {
    const gitlink = meta.startsWith('160000 ');
    if (excluded(gitlink ? `${path}/` : path, patterns, markers)) tree.delete(path);
    else {
      validate(path);
      if (gitlink) throw new Error(`submodule or nested repository at ${path} isn't supported`);
    }
  }
  return tree;
}

function compare(before, now) {
  const paths = new Set(before.keys());
  for (const path of now.keys()) paths.add(path);
  const sorted = Array.from(paths, (path) => Buffer.from(path)).sort(Buffer.compare);
  const hash = createHash('sha256');
  if (!now.size) hash.update('\n');
  const changes = [];
  for (const bytes of sorted) {
    const path = bytes.toString();
    const current = now.get(path);
    if (current) hash.update(`${current} ${path}\n`);
    if (!current) changes.push(`deleted ${path}`);
    else if (!before.has(path)) changes.push(`added ${path}`);
    else if (current !== before.get(path)) changes.push(`modified ${path}`);
  }
  return [`code-hash ${hash.digest('hex')}`, ...changes].join('\n');
}

function main(args) {
  const [command, ref] = args;
  const usage = 'usage: session-state snapshot | session-state compare <snapshot>';
  if (command === '--help' || command === '-h') return usage;
  const write = command === 'snapshot';
  if (write ? args.length !== 1 : command !== 'compare' || args.length !== 2) {
    throw new Error(usage);
  }
  const prefix = git(['rev-parse', '--show-prefix'], { error: 'not inside a Git repository' });
  const patterns = exclusions();
  if (write) return snapshot(workingTree(prefix, patterns, true));
  return compare(snapshotTree(ref, patterns), workingTree(prefix, patterns, false));
}

try {
  process.stdout.write(`${main(process.argv.slice(2))}\n`);
} catch (error) {
  console.error(`session-state: ${error.message}`);
  process.exitCode = 1;
}
