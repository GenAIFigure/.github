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
<a href="https://www.genaifigure.com/articles/llm-serving-continuous-batching-pagedattention"><img src="https://www.genaifigure.com/media/llm-serving-continuous-batching-pagedattention/assets/generated-cover.social.png" width="100%" alt="Cover image: LLM serving: continuous batching and PagedAttention"></a>
<br>
<a href="https://www.genaifigure.com/articles/llm-serving-continuous-batching-pagedattention"><b>LLM serving: continuous batching and PagedAttention</b></a>
<br>
9 December 2026
<br>
How an LLM server keeps a GPU busy: prefill and decode, the size of the KV cache, iteration-level scheduling, paged KV memory, chunked...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/transformer-attention-step-by-step"><img src="https://www.genaifigure.com/media/transformer-attention-step-by-step/assets/generated-cover.social.png" width="100%" alt="Cover image: Transformer attention, step by step"></a>
<br>
<a href="https://www.genaifigure.com/articles/transformer-attention-step-by-step"><b>Transformer attention, step by step</b></a>
<br>
6 December 2026
<br>
How a transformer layer computes attention, from embeddings to the output projection: queries, keys and values, scaling, the causal mask...
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/pdf-to-structured-data-extraction-pipeline"><img src="https://www.genaifigure.com/media/pdf-to-structured-data-extraction-pipeline/assets/generated-cover.social.png" width="100%" alt="Cover image: From PDF to structured data: a document extraction pipeline end to end"></a>
<br>
<a href="https://www.genaifigure.com/articles/pdf-to-structured-data-extraction-pipeline"><b>From PDF to structured data: a document extraction pipeline end to end</b></a>
<br>
3 December 2026
<br>
How a PDF becomes a validated record: what the file really contains, text layers and OCR, layout and reading order, tables, schema...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/ternary-bonsai-2-5-27b-tool-calling-model-in-8-gb"><img src="https://www.genaifigure.com/media/ternary-bonsai-2-5-27b-tool-calling-model-in-8-gb/assets/generated-cover.social.png" width="100%" alt="Cover image: Ternary Bonsai 2.5 27B: a 27B tool-calling model in under 8 GB"></a>
<br>
<a href="https://www.genaifigure.com/articles/ternary-bonsai-2-5-27b-tool-calling-model-in-8-gb"><b>Ternary Bonsai 2.5 27B: a 27B tool-calling model in under 8 GB</b></a>
<br>
1 December 2026
<br>
Prism ML packs a 27B agent model into ternary weights at 1.76 bits per weight. What ternary weights are, which GGUF file fits which...
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/mcp-events-extension-poll-push-webhook"><img src="https://www.genaifigure.com/media/mcp-events-extension-poll-push-webhook/assets/generated-cover.social.png" width="100%" alt="Cover image: MCP events: subscribe to what happens upstream instead of polling a tool"></a>
<br>
<a href="https://www.genaifigure.com/articles/mcp-events-extension-poll-push-webhook"><b>MCP events: subscribe to what happens upstream instead of polling a tool</b></a>
<br>
30 November 2026
<br>
The MCP Events extension (SEP-3415) lets a client subscribe to upstream events and receive them by poll, push or webhook, with cursors...
</td>
<td width="50%" valign="top">
<a href="https://www.genaifigure.com/articles/agent-framework-pypi-compromise-check-and-harden"><img src="https://www.genaifigure.com/media/agent-framework-pypi-compromise-check-and-harden/assets/generated-cover.social.png" width="100%" alt="Cover image: The Agent Framework PyPI compromise: check your environments and harden installs"></a>
<br>
<a href="https://www.genaifigure.com/articles/agent-framework-pypi-compromise-check-and-harden"><b>The Agent Framework PyPI compromise: check your environments and harden installs</b></a>
<br>
29 November 2026
<br>
Two unauthorized agent-framework releases on PyPI ran code at every Python start through a .pth file. How that works, a stdlib script to...
</td>
</tr>
</table>

<!-- LATEST-ARTICLES:END -->

[All articles on genaifigure.com](https://www.genaifigure.com)

---

<p align="center"><sub><a href="https://www.genaifigure.com">genaifigure.com</a> &middot; Founded by <a href="https://www.skengineer.be/en">Sritharan K</a> &middot; Belgium</sub></p>
