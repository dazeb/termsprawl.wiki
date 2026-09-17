# termsprawl

A spatial terminal manager for Linux. Real terminals, editors, and agent
sessions live as draggable nodes on one infinite pan/zoom canvas.

This wiki documents the codebase architecture, section by section.

## Contents

### App Shell & Platform Foundations

- [Electron Main Process & Window Lifecycle](Electron-Main-Process-%26-Window-Lifecycle)
- [Preload Bridge & IPC Contract](Preload-Bridge-%26-IPC-Contract)
- [Shared Domain Types and File/URL Helpers](Shared-Domain-Types-and-File-URL-Helpers)
- [Renderer Bootstrap & App Composition](Renderer-Bootstrap-%26-App-Composition)
- [Build Targets & TypeScript Configuration](Build-Targets-%26-TypeScript-Configuration)

### Canvas, Nodes & Renderer State

- [Infinite Canvas Surface & Viewport Interaction](Infinite-Canvas-Surface-%26-Viewport-Interaction)
- [Workspace, Project & Tab State](Workspace%2C-Project-%26-Tab-State)
- [Node Links, Edges & Link Inspector](Node-Links%2C-Edges-%26-Link-Inspector)
- [Sticky, Group, Editor & Diff Nodes](Sticky%2C-Group%2C-Editor-%26-Diff-Nodes)
- [Keyboard Canvas Navigation & Cross-Panel Requests](Keyboard-Canvas-Navigation-%26-Cross-Panel-Requests)
- [Theme, Accent & Visual Language](Theme%2C-Accent-%26-Visual-Language)
- [Boot Overlay, Onboarding & Shared UI Kit](Boot-Overlay%2C-Onboarding-%26-Shared-UI-Kit)

### Terminals & Session Continuity

- [PTY Lifecycle & Terminal Sessions](PTY-Lifecycle-%26-Terminal-Sessions)
- [tmux Session Naming & Reattach](tmux-Session-Naming-%26-Reattach)
- [Scrollback Snapshots & Cold Replay](Scrollback-Snapshots-%26-Cold-Replay)
- [Terminal Node Rendering (xterm.js)](Terminal-Node-Rendering-%28xterm.js%29)
- [SSH Remote Projects, Terminals & Files](SSH-Remote-Projects%2C-Terminals-%26-Files)

### Persistence, Projects & Files

- [Workspace Store & Project File Layout](Workspace-Store-%26-Project-File-Layout)
- [Project Scope, Deletion & Worktree Registry](Project-Scope%2C-Deletion-%26-Worktree-Registry)
- [Workspace Bundle Export/Import](Workspace-Bundle-Export-Import)
- [File Service & File Tree UI](File-Service-%26-File-Tree-UI)

### Agent Runtime & Tooling

- [Agent Status Model & Hook Normalization](Agent-Status-Model-%26-Hook-Normalization)
- [Hook Server & CLI Hook Installers](Hook-Server-%26-CLI-Hook-Installers)
- [Agent Launch, CLI Probing & Managed Accounts](Agent-Launch%2C-CLI-Probing-%26-Managed-Accounts)
- [Agent Tool Protocol & In-Process Server](Agent-Tool-Protocol-%26-In-Process-Server)
- [Agent Tool Client, CLI & MCP Entry](Agent-Tool-Client%2C-CLI-%26-MCP-Entry)
- [Transcripts, Context Discovery & Context CLI](Transcripts%2C-Context-Discovery-%26-Context-CLI)
- [Agent Canvas State & Status Badges](Agent-Canvas-State-%26-Status-Badges)

### Chat Nodes & Model Providers

- [Chat Runtime, Conversation & Cost](Chat-Runtime%2C-Conversation-%26-Cost)
- [Model Provider Adapters & Streaming](Model-Provider-Adapters-%26-Streaming)
- [Chat Tool Calling & Project Tools](Chat-Tool-Calling-%26-Project-Tools)
- [Chat Node UI](Chat-Node-UI)

### Git & Source Control

- [Git Service Core](Git-Service-Core)
- [Source Control Panel](Source-Control-Panel)
- [AI Commit Message Generation](AI-Commit-Message-Generation)
- [GitHub Clone & Import Pipelines](GitHub-Clone-%26-Import-Pipelines)

### Embedded Browser Nodes

- [Browser Manager & Guest Runtime](Browser-Manager-%26-Guest-Runtime)
- [CDP Facade & Browser Agent Server](CDP-Facade-%26-Browser-Agent-Server)
- [Browser Navigation Policy & Node UI](Browser-Navigation-Policy-%26-Node-UI)

### Server Edition

- [Server Bootstrap & HTTP/WebSocket Entry](Server-Bootstrap-%26-HTTP-WebSocket-Entry)
- [RPC Dispatch, Handlers & Service Bridges](RPC-Dispatch%2C-Handlers-%26-Service-Bridges)
- [Renderer Shim & Server Boundary](Renderer-Shim-%26-Server-Boundary)
- [Server Auth & Security Boundary](Server-Auth-%26-Security-Boundary)

### Relay & Remote Access

- [Relay Hub & WebSocket Frame Routing](Relay-Hub-%26-WebSocket-Frame-Routing)
- [Relay End-to-End Cryptography](Relay-End-to-End-Cryptography)
- [Relay Auth, Invites, Store & Admin API](Relay-Auth%2C-Invites%2C-Store-%26-Admin-API)
- [Relay Client, Pairing & Terminal Tunneling](Relay-Client%2C-Pairing-%26-Terminal-Tunneling)
- [Relay Trust UI](Relay-Trust-UI)

### Integrations & Secondary Surfaces

- [Telegram Bot, Commands & Pairing](Telegram-Bot%2C-Commands-%26-Pairing)
- [A2A Peers: Protocol, Client & Server](A2A-Peers%3A-Protocol%2C-Client-%26-Server)
- [Node Link Engine, Registry & Scheduler](Node-Link-Engine%2C-Registry-%26-Scheduler)
- [Cloud Spaces, Snapshots & Sync](Cloud-Spaces%2C-Snapshots-%26-Sync)

### Settings, Updates & Maintenance

- [App Settings Store & Persistence](App-Settings-Store-%26-Persistence)
- [Settings Panel & Capability Pages](Settings-Panel-%26-Capability-Pages)
- [Capability Settings: MCP, Plugins, Skills, Subagents & Usage](Capability-Settings%3A-MCP%2C-Plugins%2C-Skills%2C-Subagents-%26-Usage)
- [Hook & Slash Command Settings](Hook-%26-Slash-Command-Settings)
- [Updates & Announcements](Updates-%26-Announcements)
- [Release & Context Tooling Scripts](Release-%26-Context-Tooling-Scripts)
