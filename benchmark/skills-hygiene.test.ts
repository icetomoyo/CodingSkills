// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Layer 1 zero-network static hygiene tests for all CodingSkills skills.
 * Run: node --test --test-timeout=60000 benchmark/skills-hygiene.test.ts
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..');
const SKILLS_DIR = path.join(REPO_ROOT, 'skills');

interface ParsedSkill {
  dirName: string;
  filePath: string;
  raw: string;
  lines: number;
  name: string;
  description: string;
  userInvoked: boolean;
}

function parseFrontmatter(raw: string, filePath: string): {
  name: string;
  description: string;
  userInvoked: boolean;
} {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  assert.ok(match, `Missing YAML frontmatter in ${filePath}`);
  const fm = match[1];

  const nameMatch = fm.match(/^name:\s*(.+)$/m);
  assert.ok(nameMatch, `Missing "name" in frontmatter of ${filePath}`);
  const name = nameMatch[1].trim().replace(/^["']|["']$/g, '');

  const descMatch = fm.match(/^description:\s*(.+)$/m);
  assert.ok(descMatch, `Missing "description" in frontmatter of ${filePath}`);
  const description = descMatch[1].trim().replace(/^["']|["']$/g, '');

  const disableMatch = fm.match(/^disable-model-invocation:\s*(true|false)\s*$/m);
  const userInvoked = disableMatch?.[1] === 'true';

  return { name, description, userInvoked };
}

function loadAllSkills(): ParsedSkill[] {
  const entries = fs
    .readdirSync(SKILLS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .sort((a, b) => a.name.localeCompare(b.name));

  return entries.map((entry) => {
    const filePath = path.join(SKILLS_DIR, entry.name, 'SKILL.md');
    assert.ok(fs.existsSync(filePath), `Missing SKILL.md in skills/${entry.name}`);
    const raw = fs.readFileSync(filePath, 'utf8');
    const lines = raw.split(/\r?\n/).length;
    const { name, description, userInvoked } = parseFrontmatter(raw, filePath);
    return {
      dirName: entry.name,
      filePath,
      raw,
      lines,
      name,
      description,
      userInvoked,
    };
  });
}

describe('CodingSkills Layer 1 static hygiene', () => {
  const skills = loadAllSkills();

  it('every skill has valid frontmatter matching its directory name', () => {
    assert.ok(skills.length >= 26, `Expected at least 26 skills, got ${skills.length}`);
    for (const s of skills) {
      assert.equal(s.name, s.dirName, `Frontmatter name "${s.name}" != dir "${s.dirName}"`);
      assert.ok(s.description.length > 0, `Empty description in ${s.dirName}`);
    }
  });

  it('every local markdown link inside skills/ resolves and stays self-contained', () => {
    const mdFiles: string[] = [];
    function walk(dir: string) {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) walk(full);
        else if (entry.name.endsWith('.md')) mdFiles.push(full);
      }
    }
    walk(SKILLS_DIR);

    const linkRe = /\[[^\]]*\]\(([^)]+)\)/g;
    for (const file of mdFiles) {
      const content = fs
        .readFileSync(file, 'utf8')
        .replace(/^```[\s\S]*?^```/gm, '');
      for (const m of content.matchAll(linkRe)) {
        const target = m[1].trim().split('#')[0];
        if (
          !target ||
          target.startsWith('http://') ||
          target.startsWith('https://') ||
          target.startsWith('mailto:')
        ) {
          continue;
        }
        const resolved = path.resolve(path.dirname(file), target);
        assert.ok(
          resolved.startsWith(SKILLS_DIR),
          `Link "${target}" in ${path.relative(REPO_ROOT, file)} escapes skills/ (breaks cp -r skills/* install)`,
        );
        assert.ok(
          fs.existsSync(resolved),
          `Broken link "${target}" in ${path.relative(REPO_ROOT, file)}`,
        );
      }
    }
  });

  it('which-skill quick-reference table stays 100% synced with skills/ directories and invocation modes', () => {
    const whichPath = path.join(SKILLS_DIR, 'which-skill', 'SKILL.md');
    const content = fs.readFileSync(whichPath, 'utf8');
    const rowRe = /^\|\s*`?\/?([a-z0-9-]+)`?\s*\|\s*(model|user)\s*\|/gm;
    const listed = new Map<string, 'model' | 'user'>();
    for (const m of content.matchAll(rowRe)) {
      listed.set(m[1], m[2] as 'model' | 'user');
    }

    for (const s of skills) {
      const expectedMode = s.userInvoked ? 'user' : 'model';
      assert.ok(
        listed.has(s.dirName),
        `Skill "${s.dirName}" is missing from skills/which-skill/SKILL.md table`,
      );
      assert.equal(
        listed.get(s.dirName),
        expectedMode,
        `Invocation mismatch for "${s.dirName}" in which-skill: expected ${expectedMode}, got ${listed.get(s.dirName)}`,
      );
    }

    const dirSet = new Set(skills.map((s) => s.dirName));
    for (const name of listed.keys()) {
      assert.ok(dirSet.has(name), `Stale entry "${name}" in which-skill does not exist under skills/`);
    }
  });

  it('keeps security and conciseness invariants intact', () => {
    const htmlReport = fs.readFileSync(
      path.join(SKILLS_DIR, 'improve-codebase-architecture', 'HTML-REPORT.md'),
      'utf8',
    );
    assert.ok(
      !htmlReport.includes('securityLevel: "loose"') &&
        !htmlReport.includes("securityLevel: 'loose'"),
      'HTML-REPORT.md must not set Mermaid securityLevel to loose',
    );

    const byName = new Map(skills.map((s) => [s.dirName, s]));
    for (const retired of ['grill-me', 'grill-with-docs', 'domain-modeling', 'wait-what', 'prototype']) {
      assert.ok(!byName.has(retired), `Retired skill "${retired}" must not exist under skills/`);
    }
    for (const concise of [
      'verify',
      'interrogate',
      'deslop',
      'arena',
      'council',
      'adr',
      'glossary',
      'grilling',
      'design-principles',
      'project-goals',
      'empirical-research',
    ]) {
      const s = byName.get(concise);
      assert.ok(s, `Expected skill "${concise}" to exist`);
      assert.ok(s.lines <= 55, `Skill "${concise}" should stay concise <= 55 lines (got ${s.lines})`);
    }
    const smartRelease = byName.get('smart-release');
    assert.ok(smartRelease && smartRelease.lines <= 75, `smart-release SKILL.md should stay slim <= 75 lines (got ${smartRelease?.lines})`);

    // Ensure no orphan references to retired skills or DESIGN-IT-TWICE.md remain inside skills/
    const orphanRe = /\b(grill-me|grill-with-docs|domain-modeling|wait-what)\b|`prototype`|skills\/prototype|DESIGN-IT-TWICE\.md/;
    const mdFiles: string[] = [];
    (function walk(dir: string) {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) walk(full);
        else if (entry.name.endsWith('.md')) mdFiles.push(full);
      }
    })(SKILLS_DIR);
    for (const file of mdFiles) {
      const text = fs.readFileSync(file, 'utf8').replace(/^>\s*Adapted from .*$/gm, '');
      const hit = text.match(orphanRe);
      assert.ok(!hit, `Orphan reference "${hit?.[0]}" in ${path.relative(REPO_ROOT, file)}`);
    }
  });
});
