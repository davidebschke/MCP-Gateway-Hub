# MCP-Gateway-Hub concept

MCP-Gateway-Hub is a local gateway that puts your Model Context Protocol (MCP) servers behind one place that you control. This page describes the planned design. The features are not built yet.

## About the hub

MCP clients connect to the hub instead of connecting to each server. The hub forwards tool calls to the servers and gives you a web dashboard to manage them.

Use the hub if you use several MCP servers and don't want to set up and control each one in every client. It also lets you limit which tools a client can use, and see how often the tools are called.

The hub runs on your own computer for one person. It ships without any servers: you add, change, and remove your own local servers, which use standard input and output (stdio), and remote servers, which use Hypertext Transfer Protocol (HTTP). You can also turn off a whole server without removing it. The hub then no longer offers its tools.

## About categories and endpoints

Each server belongs to exactly one category. A client connects to one of two kinds of endpoint.

| Endpoint | Tools that the client sees |
|:--|:--|
| `/mcp` | All tools that the client has access to |
| `/mcp/CATEGORY` | Only the tools of one category that the client has access to |

Replace `CATEGORY` with the name of a category. Tool names start with the server name, such as `github_create_pr`, so that tools with the same name do not collide.

## About access

Each client has its own identity. A client sees and calls a tool only if both conditions are true:

* The tool is turned on globally.
* The tool is not blocked for that client.

Newly discovered tools are turned off until you turn them on, so that a server update cannot silently add a destructive tool.

## About the audit log and statistics

The audit log records which client called which tool, when, how long the call took, and whether it succeeded. It does not record arguments or results, because they can contain passwords or private data.

Line charts show the number of calls over time. You can filter them by server, tool, and client. The charts use the data of the audit log.

## About security

A local server is a program that the hub starts on your computer. Anyone who can manage the hub can therefore run programs. To limit this risk, the hub listens only on your computer, checks where requests come from, and requires a token for management.

The hub treats every Uniform Resource Locator (URL), start argument, environment variable value, and HTTP header value as secret. It stores them encrypted and keeps the key in the credential store of your operating system. It also keeps them out of its logs. The responses of the management interface hide them, except for the scheme, host, and port of a URL. To edit a server, you can request its full URL and start arguments with the management token.

Other programs that run under your account can still read the start arguments of a running server, so prefer environment variables for credentials. For remote servers, prefer HTTP headers over keys in the URL, because the remote server can log the URL.

Until the second stage, any program on your computer can call the tools through the hub.

## About the dashboard design

The dashboard uses a dark navy theme with a cyan accent color, rounded cards with thin borders, line icons, and toggle switches.

| Area | Content |
|:--|:--|
| Icon bar on the far left | Navigation: overview, statistics, clients and access, audit log |
| Left column | Categories, with the selected one filled in the accent color |
| Center | Server cards of the selected category, with status, and a button to add a server |
| Right column | Tools of the selected server with switches, and a small chart of recent calls |

Active server cards have an accent border.

## About the tech stack

| Area | Choice |
|:--|:--|
| Backend | Python, FastAPI, Uvicorn |
| Charts | Recharts |
| Credentials | cryptography and keyring |
| Frontend | React with TypeScript, built with Vite |
| MCP | FastMCP 4.2 |
| Storage | SQLite with SQLAlchemy |

The backend also serves the built dashboard, so the hub runs as a single process.

## About the stages

The hub is built in four stages. Each stage is usable on its own.

1. Gateway core: your servers, categories, endpoints, and server status
1. Control: client identities, tool switches, blocks for each client, and the audit log
1. Dashboard
1. Statistics

Resources and prompts of MCP servers, OAuth sign-in to remote servers, and use by a team are not part of these stages.

## Next steps

The first stage is the gateway core. Its plan is in the `openspec` directory, written in German.
