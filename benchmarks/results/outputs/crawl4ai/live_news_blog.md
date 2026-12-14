[Skip to content](https://blog.cloudflare.com/markdown-for-agents/#main-content)
The way content and businesses are discovered online is changing rapidly. In the past, traffic originated from traditional search engines, and SEO determined who got found first. Now the traffic is increasingly coming from AI crawlers and agents that demand structured data within the often-unstructured Web that was built for humans.
As a business, to continue to stay ahead, now is the time to consider not just human visitors, or traditional wisdom for SEO-optimization, but start to treat agents as first-class citizens. 
##  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#why-markdown-is-important)Why markdown is important
Feeding raw HTML to an AI is like paying by the word to read packaging instead of the letter inside. A simple `## About Us` on a page in markdown costs roughly 3 tokens; its HTML equivalent – `<h2 class="section-title" id="about">About Us</h2>` – burns 12-15, and that's before you account for the `<div>` wrappers, nav bars, and script tags that pad every real web page and have zero semantic value.
This blog post you’re reading takes 16,180 tokens in HTML and 3,150 tokens when converted to markdown. **That’s a 80% reduction in token usage**.
[_Markdown_](https://en.wikipedia.org/wiki/Markdown) has quickly become the _lingua franca_ for agents and AI systems as a whole. The format’s explicit structure makes it ideal for AI processing, ultimately resulting in better results while minimizing token waste.
The problem is that the Web is made of HTML, not markdown, and page weight has been [_steadily increasing_](https://almanac.httparchive.org/en/2025/page-weight#page-weight-over-time) over the years, making pages hard to parse. For agents, their goal is to filter out all non-essential elements and scan the relevant content.
The conversion of HTML to markdown is now a common step for any AI pipeline. Still, this process is far from ideal: it wastes computation, adds costs and processing complexity, and above all, it may not be how the content creator intended their content to be used in the first place.
What if AI agents could bypass the complexities of intent analysis and document conversion, and instead receive structured markdown directly from the source?
##  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#convert-html-to-markdown-automatically)Convert HTML to markdown, automatically
Cloudflare's network now supports real-time content conversion at the source, for [_enabled zones_](https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/?cf_page=markdown-for-agents%2F) using [_content negotiation_](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Content_negotiation) headers. Now when AI systems request pages from any website that uses Cloudflare and has Markdown for Agents enabled, they can express the preference for text/markdown in the request. Our network will automatically and efficiently convert the HTML to markdown, when possible, on the fly.
Here’s how it works. To fetch the markdown version of any page from a zone with Markdown for Agents enabled, the client needs to add the **Accept** negotiation header with `text/markdown` as one of the options. Cloudflare will detect this, fetch the original HTML version from the origin, and convert it to markdown before serving it to the client.
Here's a curl example with the Accept negotiation header requesting a page from our developer documentation:

```
curl https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/ \
H "Accept: text/markdown"

```

Or if you’re building an AI Agent using Workers, you can use TypeScript:

```
const r = await fetch(
  `https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/`,

    headers: {
      Accept: "text/markdown, text/html",



const tokenCount = r.headers.get("x-markdown-tokens");
const markdown = await r.text();

```

We already see some of the most popular coding agents today – like Claude Code and OpenCode – send these accept headers with their requests for content. Now, the response to this request is formatted in markdown. It's that simple. 

```
HTTP/2 200
date: Wed, 11 Feb 2026 11:44:48 GMT
content-type: text/markdown; charset=utf-8
content-length: 2899
vary: accept
x-markdown-tokens: 725
content-signal: ai-train=yes, search=yes, ai-input=yes


title: Markdown for Agents · Cloudflare Agents docs


## What is Markdown for Agents

The ability to parse and convert HTML to Markdown has become foundational for AI.


```

Note that we include an `x-markdown-tokens` header with the converted response that indicates the estimated number of tokens in the markdown document. You can use this value in your flow, for example to calculate the size of a context window or to decide on your chunking strategy.
Here’s a diagram of how it works:
###  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#content-signals-policy)Content Signals Policy
During our last Birthday Week, Cloudflare [_announced_](https://blog.cloudflare.com/content-signals-policy/) Content Signals — [_a framework_](http://contentsignals.org) that allows anyone to express their preferences for how their content can be used after it has been accessed. 
When you return markdown, you want to make sure your content is being used by the Agent or AI crawler. That’s why Markdown for Agents converted responses include the `Content-Signal: ai-train=yes, search=yes, ai-input=yes` header signaling that indicates content can be used for AI Training, Search results and AI Input, which includes agentic use. Markdown for Agents will provide options to define custom Content Signal policies in the future.
Check our dedicated [_Content Signals_](https://contentsignals.org/) page for more information on this framework.
###  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#try-it-with-the-cloudflare-blog-developer-documentation)Try it with the Cloudflare Blog & Developer Documentation 
We enabled this feature in our [_Developer Documentation_](https://developers.cloudflare.com/?cf_page=markdown-for-agents%2F) and our [_Blog_](https://blog.cloudflare.com/), inviting all AI crawlers and agents to consume our content using markdown instead of HTML.
Try it out now by requesting this blog with `Accept: text/markdown`.

```
curl https://blog.cloudflare.com/markdown-for-agents/ \
H "Accept: text/markdown"
```

The result is:

```

description: The way content is discovered online is shifting, from traditional search engines to AI agents that need structured data from a Web built for humans. It’s time to consider not just human visitors, but start to treat agents as first-class citizens. Markdown for Agents automatically converts any HTML page requested from our network to markdown.
title: Introducing Markdown for Agents
image: https://blog.cloudflare.com/images/markdown-for-agents.png


# Introducing Markdown for Agents

The way content and businesses are discovered online is changing rapidly. In the past, traffic originated from traditional search engines and SEO determined who got found first. Now the traffic is increasingly coming from AI crawlers and agents that demand structured data within the often-unstructured Web that was built for humans.


```

###  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#other-ways-to-convert-to-markdown)Other ways to convert to Markdown
If you’re building AI systems that require arbitrary document conversion from outside Cloudflare or Markdown for Agents is not available from the content source, we provide other ways to convert documents to Markdown for your applications:
  * Workers AI [_AI.toMarkdown()_](https://developers.cloudflare.com/workers-ai/features/markdown-conversion/?cf_page=markdown-for-agents%2F) supports multiple document types, not just HTML, and summarization.
  * Browser Rendering [_/markdown_](https://developers.cloudflare.com/browser-rendering/rest-api/markdown-endpoint/?cf_page=markdown-for-agents%2F) REST API supports markdown conversion if you need to render a dynamic page or application in a real browser before converting it.


##  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#tracking-markdown-usage)Tracking markdown usage
Anticipating a shift in how AI systems browse the Web, Cloudflare Radar now includes content type insights for AI bot and crawler traffic, both globally on the [_AI Insights_](https://radar.cloudflare.com/ai-insights?cf_page=markdown-for-agents%2F#content-type) page and in the [_individual bot_](https://radar.cloudflare.com/bots/directory/gptbot?cf_page=markdown-for-agents%2F) information pages.
The new `content_type` dimension and filter shows the distribution of content types returned to AI agents and crawlers, grouped by [_MIME type_](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/MIME_types) category. 
You can also see the requests for markdown filtered by a specific agent or crawler. Here are the requests that return markdown to OAI-Searchbot, the crawler used by OpenAI to power ChatGPT’s search: 
This new data will allow us to track the evolution of how AI bots, crawlers, and agents are consuming Web content over time. As always, everything on Radar is freely accessible via the [_public APIs_](https://developers.cloudflare.com/api/resources/radar/?cf_page=markdown-for-agents%2F) and the [_Data Explorer_](https://radar.cloudflare.com/explorer?dataSet=ai.bots&groupBy=content_type&filters=userAgent%253DGPTBot&timeCompare=1&cf_page=markdown-for-agents%2F). 
##  [Copy link](https://blog.cloudflare.com/markdown-for-agents/#start-using-today)Start using today
To enable Markdown for Agents for your zone, log into the Cloudflare [_dashboard_](https://dash.cloudflare.com/?cf_page=markdown-for-agents%2F), select your account, select the zone, look for Quick Actions and toggle the Markdown for Agents button to enable. This feature is available today in Beta at no cost for Pro, Business and Enterprise plans, as well as SSL for SaaS customers.
You can find more information about Markdown for Agents on our[ Developer Docs](https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/?cf_page=markdown-for-agents%2F). We welcome your feedback as we continue to refine and enhance this feature. We’re curious to see how AI crawlers and agents navigate and adapt to the unstructured nature of the Web as it evolves.
## Related tags
Follow on Social Media
  * Cloudflare


## Subscribe to receive notifications of new posts
Search is temporarily unavailable.
[Login opens in a new tab](https://dash.cloudflare.com/login?cf_page=markdown-for-agents%2F)[Dashboard opens in a new tab](https://dash.cloudflare.com?cf_page=markdown-for-agents%2F)[Contact Sales opens in a new tab](https://www.cloudflare.com/resource/contact-enterprise-sales/?cf_page=markdown-for-agents%2F)[Start Building opens in a new tab](https://dash.cloudflare.com/sign-up?cf_page=markdown-for-agents%2F)
[ opens in a new tab](https://x.com/cloudflare)[ opens in a new tab](https://www.linkedin.com/company/cloudflare-inc-)[ opens in a new tab](https://blog.cloudflare.com/rss/)
All Categories
  * [Policy & Legal](https://blog.cloudflare.com/tag/policy/)
  * [Speed & Reliability](https://blog.cloudflare.com/tag/speed-and-reliability/)
  * [Life at Cloudflare](https://blog.cloudflare.com/tag/life-at-cloudflare/)


English
  * This Post is Available in


  * Switch Site Language
  * [Español (Latinoamérica)](https://blog.cloudflare.com/es-la/)
  * [Bahasa Indonesia](https://blog.cloudflare.com/id-id/)


LightDark
