# PC setup: asset download and room redesign

## 1. One-time setup (Windows, PowerShell)
```
git clone https://github.com/immortal71/Project-oz
cd Project-oz
git checkout portfolio-3d
npm install -g @anthropic-ai/claude-code
claude
```
Blender MCP (lets Claude see the Blender viewport): install Blender 4.x+, then
`uvx blender-mcp` and the addon from https://github.com/ahujasid/blender-mcp

## 2. Download rules
- Take `.glb` or `.gltf` where offered. Avoid FBX/USDZ.
- Folder per object: `assets_in/<name>/model.glb` and `assets_in/<name>/LICENSE.txt`
  (title, author, URL, licence). CC-BY needs credit, CC0 does not.
- Needed: wardrobe (double door, shelves inside), telescope, person/character, bike,
  bookshelf, and anything else that looks cheap. Keep whiteboard as is.
- Colour target: dark walnut and charcoal, warm lamp amber, cool moonlight blue. No bright primary colours.

## 3. Prompt to paste into Claude Code on the PC
Read AGENTS.md, SPEC.md, CONTENT.md and this file. Look in my Downloads folder for
.glb/.gltf files I just downloaded, sort them into assets_in/<name>/ with a LICENSE.txt
each, convert with gltf-transform, and swap them into web/viewer/viewer.js in place of
the scratch-built objects. Check scale and colour fit against the room. Commit only as
me with no AI co-author or attribution lines, and push to portfolio-3d.
