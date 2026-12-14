<a href="https://www.genaifigure.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/GenAIFigure/.github/main/profile/assets/banner-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/GenAIFigure/.github/main/profile/assets/banner-light.png">
    <img src="https://raw.githubusercontent.com/GenAIFigure/.github/main/profile/assets/banner-light.png" width="100%" alt="GenAI Figure. Intelligence Beyond Boundaries. Based in Belgium.">
  </picture>
</a>

<p>
  <a href="https://www.genaifigure.com"><img src="https://img.shields.io/badge/Website-genaifigure.com-167b40?style=flat-square&labelColor=52635a" alt="Website: genaifigure.com"></a>
  <a href="https://www.genaifigure.com/rss.xml"><img src="https://img.shields.io/badge/RSS-feed-167b40?style=flat-square&labelColor=52635a&logo=rss&logoColor=white" alt="RSS feed"></a>
  <a href="https://www.linkedin.com/company/genai-figure/"><img src="https://img.shields.io/badge/LinkedIn-GenAI%20Figure-167b40?style=flat-square&labelColor=52635a" alt="LinkedIn: GenAI Figure"></a>
  <img src="https://img.shields.io/badge/Based%20in-Belgium%20%F0%9F%87%A7%F0%9F%87%AA-167b40?style=flat-square&labelColor=52635a" alt="Based in Belgium">
  <a href="https://opensource.org/license/mit"><img src="https://img.shields.io/badge/Projects-MIT%20license-167b40?style=flat-square&labelColor=52635a" alt="Projects: MIT license"></a>
</p>

GenAI Figure is an independent, founder-led publication on AI technology and engineering, based in Belgium. It publishes timely developments in AI with their engineering implications, explanations of how systems work, practical implementations that can be read, run and checked, and selected open source. Claims point to primary sources, and results are reported only when they were measured.

## Focus areas

- [Agentic AI](https://www.genaifigure.com/topics/agentic-ai): agent frameworks, tool calling, MCP and A2A.
- [AI Infrastructure & Cloud](https://www.genaifigure.com/topics/ai-infrastructure-cloud): LLM serving, gateways and GPU capacity.
- [AI & LLMs](https://www.genaifigure.com/topics/ai-llms): models, APIs and local open-weights models.
- [AI Evaluation](https://www.genaifigure.com/topics/ai-evaluation): pass@k, pass^k and repeatable checks for agents.
- [Developer Tools](https://www.genaifigure.com/topics/developer-tools): Python supply chain security and developer tooling.

## Open source

<table>
<tr>
<td width="50%" valign="top">

### [agent-reliability-runner](https://github.com/GenAIFigure/agent-reliability-runner)

Runs an agent task n times per case and reports pass@k, pass^k and a 95% Wilson interval, with a JUnit report and a CI gate.

<sub>Python 3.12+ &middot; HTTP service, CLI and SQLite &middot; MIT</sub>

[Repository](https://github.com/GenAIFigure/agent-reliability-runner) &middot; [Article](https://www.genaifigure.com/articles/agent-reliability-pass-at-k-google-adk)

</td>
<td width="50%" valign="top">

### [deferred-broker](https://github.com/GenAIFigure/deferred-broker)

Sends LLM work to the discounted deferred tiers of OpenAI and Google, picks the cheapest tier that meets the deadline and reports list-price savings.

<sub>Python 3.12+ &middot; HTTP service and SQLite &middot; MIT</sub>

[Repository](https://github.com/GenAIFigure/deferred-broker) &middot; [Article](https://www.genaifigure.com/articles/deferred-inference-google-deferred-tier-openai-windows)

</td>
</tr>
</table>

## Latest articles

<!-- LATEST-ARTICLES:START -->

<table>
<tr>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/specter3-128-byte-embeddings-paper-search"><img src="https://www.genaifigure.com/media/specter3-128-byte-embeddings-paper-search/assets/generated-cover.social.png" width="100%" alt="Cover image: Can a 128-byte embedding find the right research paper?"></a>
<br>
<a href="https://www.genaifigure.com/articles/specter3-128-byte-embeddings-paper-search"><b>Can a 128-byte embedding find the right research paper?</b></a>
<br>
14 December 2026
<br>
Ai2&#x27;s SPECTER3 embeds papers so that 1,024 sign bits, 128 bytes per paper, still rank well. How the codes work, what Ai2 reports, and a...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/gemini-4-cache-write-charge"><img src="https://www.genaifigure.com/media/gemini-4-cache-write-charge/assets/generated-cover.social.png" width="100%" alt="Cover image: Gemini 4 cache writes cost 1.25x from 12 January: when caching still pays"></a>
<br>
<a href="https://www.genaifigure.com/articles/gemini-4-cache-write-charge"><b>Gemini 4 cache writes cost 1.25x from 12 January: when caching still pays</b></a>
<br>
13 December 2026
<br>
From 12 January 2027 every token written to the Gemini 4 implicit cache costs 1.25x the base input rate. Where caching still pays, which...
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/claude-async-tools-long-running-tool-calls"><img src="https://www.genaifigure.com/media/claude-async-tools-long-running-tool-calls/assets/generated-cover.social.png" width="100%" alt="Cover image: Claude async tools: keep the agent working while a tool runs"></a>
<br>
<a href="https://www.genaifigure.com/articles/claude-async-tools-long-running-tool-calls"><b>Claude async tools: keep the agent working while a tool runs</b></a>
<br>
12 December 2026
<br>
Async tools on the Claude Messages API let your app answer a slow tool call with a running result and send the outcome later. What...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/secrets-in-llm-trace-spans"><img src="https://www.genaifigure.com/media/secrets-in-llm-trace-spans/assets/generated-cover.social.png" width="100%" alt="Cover image: Secrets in your traces: keep API keys out of LLM spans"></a>
<br>
<a href="https://www.genaifigure.com/articles/secrets-in-llm-trace-spans"><b>Secrets in your traces: keep API keys out of LLM spans</b></a>
<br>
11 December 2026
<br>
Two Braintrust SDK advisories show how a tracing wrapper can copy API keys into span metadata. What was affected, what to check now, and...
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/databricks-genie-one-mcp-december-default-grant"><img src="https://www.genaifigure.com/media/databricks-genie-one-mcp-december-default-grant/assets/generated-cover.social.png" width="100%" alt="Cover image: Who can call Databricks Genie One MCP after the December default grant?"></a>
<br>
<a href="https://www.genaifigure.com/articles/databricks-genie-one-mcp-december-default-grant"><b>Who can call Databricks Genie One MCP after the December default grant?</b></a>
<br>
10 December 2026
<br>
Databricks is adding a managed policy that gives every account user and service principal EXECUTE on its own MCPs, Genie One included...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/llm-serving-continuous-batching-pagedattention"><img src="https://www.genaifigure.com/media/llm-serving-continuous-batching-pagedattention/assets/generated-cover.social.png" width="100%" alt="Cover image: LLM serving: continuous batching and PagedAttention"></a>
<br>
<a href="https://www.genaifigure.com/articles/llm-serving-continuous-batching-pagedattention"><b>LLM serving: continuous batching and PagedAttention</b></a>
<br>
9 December 2026
<br>
How an LLM server keeps a GPU busy: prefill and decode, the size of the KV cache, iteration-level scheduling, paged KV memory, chunked...
</td>
</tr>
</table>

<!-- LATEST-ARTICLES:END -->

[All articles on genaifigure.com](https://www.genaifigure.com)

---

<p align="center"><sub><a href="https://www.genaifigure.com">genaifigure.com</a> &middot; Founded by <a href="https://www.skengineer.be/en">Sritharan K</a> &middot; Belgium</sub></p>
