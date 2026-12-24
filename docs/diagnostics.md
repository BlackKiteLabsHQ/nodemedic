# NodeMedic Diagnostic Reference

This document describes NodeMedic's diagnostic identifiers and their current v0.2 implementation status. These are NodeMedic identifiers, not official ComfyUI error codes.

Diagnostics are emitted by the static validation engine. Each finding includes a severity, title, explanatory message, and available file/graph context; remediation guidance is included where applicable.

## Node structure

| Code | Meaning |
|---|---|
| NM101 | Invalid graph node collection or node entry. Root graph node collection errors are normally rejected by the parser; this code is used for invalid graph/node structures that reach engine validation. |
| NM103 | Invalid node input/output slot metadata or malformed output link references. |
| NM201 | Duplicate node ID within a graph or across graph scopes. |
| NM202 | Missing or invalid node type. This is a warning when the node has no non-empty string type. |
| NM203 | Missing or invalid node ID. |

## Links and connections

| Code | Meaning |
|---|---|
| NM301 | Malformed workflow link, invalid link ID/type/endpoint identifier, or malformed node-slot link reference. |
| NM302 | Link references a source or target node that does not exist in the current graph scope. |
| NM303 | Invalid or out-of-range connection slot. |
| NM304 | Duplicate link ID within a graph or across graph scopes. |
| NM305 | Node input/output link references disagree with the graph link collection, including missing node-side output references. |

## Subgraphs

| Code | Meaning |
|---|---|
| NM401 | A root-graph subgraph instance references a missing definition. |
| NM402 | Malformed subgraph definitions, including invalid definition collections, entries, required structures, or duplicate definition IDs. |
| NM403 | A nested subgraph instance references a missing definition in its definition scope. |
| NM404 | Recursive subgraph reference detected. |

## Input and process errors (not diagnostic codes)

The following conditions are reported as structured input/analysis errors and return process exit code 3; they do not produce NM diagnostic entries:

- File cannot be read or decoded as UTF-8.
- JSON syntax is invalid.
- JSON nesting exceeds the parser's safe depth.
- Input is not a supported saved UI workflow JSON document (for example, API prompt JSON).
- Analyzer recursion exceeds the safe depth.
- Directory cannot be accessed/found or report output cannot be written.

## Deferred identifiers

- **NM001** (invalid JSON) is not implemented as a diagnostic; invalid JSON is an input error.
- **NM501** (missing or incomplete workflow metadata) remains deferred to v0.3 and is not implemented in v0.2.

## Severity and exit status

Warnings are included in reports but do not cause exit code 1. One or more error-severity workflow diagnostics produce exit code 1. Input, safe-depth, directory, or report I/O failures produce exit code 3; for batch scans, these take precedence over workflow errors.
