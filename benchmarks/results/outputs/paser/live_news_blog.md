---
agent:
  instructions: "Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown."
  endpoint: "https://blog.cloudflare.com/.well-known/search?q={query}"
  method: "GET"
  documentation: "https://developers.cloudflare.com/ai-search/how-to/search-for-agents/"
description: The way content is discovered online is shifting, from traditional search engines to AI agents that need structured data from a Web built for humans. It’s time to consider not just human visitors, but start to treat agents as first-class citizens. Markdown for Agents automatically converts any HTML page requested from our network to markdown.
title: Introducing Markdown for Agents
image: https://blog.cloudflare.com/_emdash/api/media/file/01KW480AZH1B9GEE76F8D7YA9H.png
---

[Skip to content](#main-content)

[Cloudflare home](https://blog.cloudflare.com/)

[Cloudflare home](https://blog.cloudflare.com/)

![BLOG-3162 1](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW49KNAXCZXJZR485M43TH3G.png&w=1200&h=675&f=webp&fit=cover&position=center)![]()

The way content and businesses are discovered online is changing rapidly. In the past, traffic originated from traditional search engines, and SEO determined who got found first. Now the traffic is increasingly coming from AI crawlers and agents that demand structured data within the often-unstructured Web that was built for humans.

As a business, to continue to stay ahead, now is the time to consider not just human visitors, or traditional wisdom for SEO-optimization, but start to treat agents as first-class citizens. 

## Why markdown is important

Feeding raw HTML to an AI is like paying by the word to read packaging instead of the letter inside. A simple `## About Us` on a page in markdown costs roughly 3 tokens; its HTML equivalent – `<h2 class="section-title" id="about">About Us</h2>` – burns 12-15, and that's before you account for the `<div>` wrappers, nav bars, and script tags that pad every real web page and have zero semantic value.

This blog post you’re reading takes 16,180 tokens in HTML and 3,150 tokens when converted to markdown. **That’s a 80% reduction in token usage**.

[<u>Markdown</u>](https://en.wikipedia.org/wiki/Markdown) has quickly become the *lingua franca* for agents and AI systems as a whole. The format’s explicit structure makes it ideal for AI processing, ultimately resulting in better results while minimizing token waste.

The problem is that the Web is made of HTML, not markdown, and page weight has been [<u>steadily increasing</u>](https://almanac.httparchive.org/en/2025/page-weight#page-weight-over-time) over the years, making pages hard to parse. For agents, their goal is to filter out all non-essential elements and scan the relevant content.

The conversion of HTML to markdown is now a common step for any AI pipeline. Still, this process is far from ideal: it wastes computation, adds costs and processing complexity, and above all, it may not be how the content creator intended their content to be used in the first place.

What if AI agents could bypass the complexities of intent analysis and document conversion, and instead receive structured markdown directly from the source?

## Convert HTML to markdown, automatically

Cloudflare's network now supports real-time content conversion at the source, for [<u>enabled zones</u>](https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/) using [<u>content negotiation</u>](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Content_negotiation) headers. Now when AI systems request pages from any website that uses Cloudflare and has Markdown for Agents enabled, they can express the preference for text/markdown in the request. Our network will automatically and efficiently convert the HTML to markdown, when possible, on the fly.

Here’s how it works. To fetch the markdown version of any page from a zone with Markdown for Agents enabled, the client needs to add the **Accept** negotiation header with `text/markdown` as one of the options. Cloudflare will detect this, fetch the original HTML version from the origin, and convert it to markdown before serving it to the client.

Here's a curl example with the Accept negotiation header requesting a page from our developer documentation:

```
curl https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/ \
  -H "Accept: text/markdown"
```

Or if you’re building an AI Agent using Workers, you can use TypeScript:

```
const r = await fetch(
  `https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/`,
  {
    headers: {
      Accept: "text/markdown, text/html",
    },
  },
);
const tokenCount = r.headers.get("x-markdown-tokens");
const markdown = await r.text();
```

We already see some of the most popular coding agents today – like Claude Code and OpenCode – send these accept headers with their requests for content. Now, the response to this request is formatted  in markdown. It's that simple.  

```
HTTP/2 200
date: Wed, 11 Feb 2026 11:44:48 GMT
content-type: text/markdown; charset=utf-8
content-length: 2899
vary: accept
x-markdown-tokens: 725
content-signal: ai-train=yes, search=yes, ai-input=yes

---
title: Markdown for Agents · Cloudflare Agents docs
---

## What is Markdown for Agents

The ability to parse and convert HTML to Markdown has become foundational for AI.
...
```

Note that we include an `x-markdown-tokens` header with the converted response that indicates the estimated number of tokens in the markdown document. You can use this value in your flow, for example to calculate the size of a context window or to decide on your chunking strategy.

Here’s a diagram of how it works:

![]()![BLOG-3162 2](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW487Y1MMS3BFM04Z4HZKDJA.png&w=715&h=292&f=webp&fit=cover&position=center)

### Content Signals Policy

During our last Birthday Week, Cloudflare [<u>announced</u>](https://blog.cloudflare.com/content-signals-policy/) Content Signals — [<u>a framework</u>](http://contentsignals.org) that allows anyone to express their preferences for how their content can be used after it has been accessed. 

When you return markdown, you want to make sure your content is being used by the Agent or AI crawler. That’s why Markdown for Agents converted responses include the `Content-Signal: ai-train=yes, search=yes, ai-input=yes` header signaling that indicates content can be used for AI Training, Search results and AI Input, which includes agentic use. Markdown for Agents will provide options to define custom Content Signal policies in the future.

Check our dedicated [<u>Content Signals</u>](https://contentsignals.org/) page for more information on this framework.

### Try it with the Cloudflare Blog & Developer Documentation 

We enabled this feature in our [<u>Developer Documentation</u>](https://developers.cloudflare.com/) and our [<u>Blog</u>](https://blog.cloudflare.com/), inviting all AI crawlers and agents to consume our content using markdown instead of HTML.

Try it out now by requesting this blog with `Accept: text/markdown`.

```
curl https://blog.cloudflare.com/markdown-for-agents/ \
  -H "Accept: text/markdown"
```

The result is:

```
---
description: The way content is discovered online is shifting, from traditional search engines to AI agents that need structured data from a Web built for humans. It’s time to consider not just human visitors, but start to treat agents as first-class citizens. Markdown for Agents automatically converts any HTML page requested from our network to markdown.
title: Introducing Markdown for Agents
image: https://blog.cloudflare.com/images/markdown-for-agents.png
---

# Introducing Markdown for Agents

The way content and businesses are discovered online is changing rapidly. In the past, traffic originated from traditional search engines and SEO determined who got found first. Now the traffic is increasingly coming from AI crawlers and agents that demand structured data within the often-unstructured Web that was built for humans.

...
```

### Other ways to convert to Markdown

If you’re building AI systems that require arbitrary document conversion from outside Cloudflare or Markdown for Agents is not available from the content source, we provide other ways to convert documents to Markdown for your applications:

- Workers AI [<u>AI.toMarkdown()</u>](https://developers.cloudflare.com/workers-ai/features/markdown-conversion/) supports multiple document types, not just HTML, and summarization.
- Browser Rendering [<u>/markdown</u>](https://developers.cloudflare.com/browser-rendering/rest-api/markdown-endpoint/) REST API supports markdown conversion if you need to render a dynamic page or application in a real browser before converting it.

## Tracking markdown usage

Anticipating a shift in how AI systems browse the Web, Cloudflare Radar now includes content type insights for AI bot and crawler traffic, both globally on the [<u>AI Insights</u>](https://radar.cloudflare.com/ai-insights#content-type) page and in the [<u>individual bot</u>](https://radar.cloudflare.com/bots/directory/gptbot) information pages.

The new `content_type` dimension and filter shows the distribution of content types returned to AI agents and crawlers, grouped by [<u>MIME type</u>](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/MIME_types) category. 

![]()![BLOG-3162 3](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW491Z64ESRESPCGYP4VPK19.png&w=715&h=411&f=webp&fit=cover&position=center)

You can also see the requests for markdown filtered by a specific agent or crawler. Here are the requests that return markdown to OAI-Searchbot, the crawler used by OpenAI to power ChatGPT’s search: 

![]()![BLOG-3162 4](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW48NGJFS1G4J1MB37Y8BAVT.png&w=715&h=391&f=webp&fit=cover&position=center)

This new data will allow us to track the evolution of how AI bots, crawlers, and agents are consuming Web content over time. As always, everything on Radar is freely accessible via the [<u>public APIs</u>](https://developers.cloudflare.com/api/resources/radar/) and the [<u>Data Explorer</u>](https://radar.cloudflare.com/explorer?dataSet=ai.bots&groupBy=content_type&filters=userAgent%253DGPTBot&timeCompare=1). 

## Start using today

To enable Markdown for Agents for your zone, log into the Cloudflare [<u>dashboard</u>](https://dash.cloudflare.com/), select your account, select the zone, look for Quick Actions and toggle the Markdown for Agents button to enable. This feature is available today in Beta at no cost for Pro, Business and Enterprise plans, as well as SSL for SaaS customers.

![]()![BLOG-3162 5](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW44KJ6CREBM1HMAEXA3F7SM.png&w=715&h=374&f=webp&fit=cover&position=center)

You can find more information about Markdown for Agents on our [Developer Docs](https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/). We welcome your feedback as we continue to refine and enhance this feature. We’re curious to see how AI crawlers and agents navigate and adapt to the unstructured nature of the Web as it evolves.

![]()

Discuss Online

[Discuss on Hacker News (opens in a new tab)](https://news.ycombinator.com/submitlink?u=https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F&t=Introducing%20Markdown%20for%20Agents) [Discuss on X (opens in a new tab)](https://x.com/intent/post?text=Introducing+Markdown+for+Agents&url=https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F) [Share on LinkedIn (opens in a new tab)](https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F) [Share on Bluesky (opens in a new tab)](https://bsky.app/intent/compose?text=Introducing+Markdown+for+Agents+https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F) [Share on Mastodon (opens in a new tab)](https://mastodonshare.com/?text=Introducing+Markdown+for+Agents&url=https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F) [Share on Threads (opens in a new tab)](https://www.threads.net/intent/post?text=Introducing+Markdown+for+Agents+https%3A%2F%2Fblog.cloudflare.com%2Fmarkdown-for-agents%2F)

## Related tags

[Agents](https://blog.cloudflare.com/tag/agents/) [AI](https://blog.cloudflare.com/tag/ai/) [Developer Platform](https://blog.cloudflare.com/tag/developer-platform/) [Developers](https://blog.cloudflare.com/tag/developers/)

Follow on Social Media

- ![Cloudflare](https://blog.cloudflare.com/images/placeholder__cloudflare.png)Cloudflare [Cloudflare RSS feed (opens in a new tab)](https://blog.cloudflare.com/rss/) [Cloudflare on Twitter (opens in a new tab)](https://x.com/Cloudflare) [Cloudflare on LinkedIn (opens in a new tab)](https://www.linkedin.com/company/cloudflare-inc-) [Cloudflare on YouTube (opens in a new tab)](https://www.youtube.com/cloudflare) [Cloudflare on Instagram (opens in a new tab)](https://instagram.com/cloudflare) [Cloudflare on GitHub (opens in a new tab)](https://github.com/cloudflare) [Cloudflare on Bluesky (opens in a new tab)](https://bsky.app/profile/cloudflare.social) [Cloudflare on Threads (opens in a new tab)](https://www.threads.com/@cloudflare) [Cloudflare on TikTok (opens in a new tab)](https://www.tiktok.com/@cloudflare)
- ![Celso Martinho](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW45K1GG0634XMEFX9CSSGM2.png&w=64&h=64&f=webp&fit=cover&position=center) [Celso Martinho](https://blog.cloudflare.com/author/celso/) [Celso Martinho website (opens in a new tab)](https://celso.io/) [Celso Martinho on Twitter (opens in a new tab)](https://x.com/celso) [Celso Martinho on LinkedIn (opens in a new tab)](https://www.linkedin.com/in/celsomartinho/)
- ![Will Allen](https://blog.cloudflare.com/_image?href=https%3A%2F%2Fblog.cloudflare.com%2F_emdash%2Fapi%2Fmedia%2Ffile%2F01KW46K5602604SPWSJXK8RKFB.jpg&w=64&h=64&f=webp&fit=cover&position=center) [Will Allen](https://blog.cloudflare.com/author/will-allen/) [Will Allen on Twitter (opens in a new tab)](https://x.com/williamallen)

## Subscribe to receive notifications of new posts

Email address

We’ll never share your email address.

Subscribe

Thanks for subscribing! You're all set to receive our newest blog posts.

Search is temporarily unavailable.

[Login opens in a new tab](https://dash.cloudflare.com/login) [Dashboard opens in a new tab](https://dash.cloudflare.com) [Contact Sales opens in a new tab](https://www.cloudflare.com/resource/contact-enterprise-sales/) [Start Building opens in a new tab](https://dash.cloudflare.com/sign-up)

[opens in a new tab](https://x.com/cloudflare) [opens in a new tab](https://www.linkedin.com/company/cloudflare-inc-) [opens in a new tab](https://blog.cloudflare.com/rss/)

<details>

<summary>

All Categories

</summary>

- <a href="https://blog.cloudflare.com/tag/ai/">AI</a>
- <a href="https://blog.cloudflare.com/tag/developers/">Developers</a>
- <a href="https://blog.cloudflare.com/tag/cloudflare-radar/">Radar</a>
- <a href="https://blog.cloudflare.com/tag/product-news/">Product News</a>
- <a href="https://blog.cloudflare.com/tag/security/">Security</a>
- <a href="https://blog.cloudflare.com/tag/policy/">Policy &amp; Legal</a>
- <a href="https://blog.cloudflare.com/tag/zero-trust/">Zero Trust</a>
- <a href="https://blog.cloudflare.com/tag/speed-and-reliability/">Speed &amp; Reliability</a>
- <a href="https://blog.cloudflare.com/tag/life-at-cloudflare/">Life at Cloudflare</a>
- <a href="https://blog.cloudflare.com/tag/partners/">Partners</a>

</details>

<details>

<summary>

English

</summary>

- This Post is Available in
- <a href="https://blog.cloudflare.com/ja-jp/markdown-for-agents/">日本語</a>
- <a href="https://blog.cloudflare.com/ko-kr/markdown-for-agents/">한국어</a>
- <a href="https://blog.cloudflare.com/zh-tw/markdown-for-agents/">繁體中文</a>
- <a href="https://blog.cloudflare.com/zh-cn/markdown-for-agents/">简体中文</a>

* Switch Site Language
* <a href="https://blog.cloudflare.com/">English</a>
* <a href="https://blog.cloudflare.com/de-de/">Deutsch</a>
* <a href="https://blog.cloudflare.com/es-es/">Español</a>
* <a href="https://blog.cloudflare.com/es-la/">Español (Latinoamérica)</a>
* <a href="https://blog.cloudflare.com/fr-fr/">Français</a>
* <a href="https://blog.cloudflare.com/it-it/">Italiano</a>
* <a href="https://blog.cloudflare.com/ja-jp/">日本語</a>
* <a href="https://blog.cloudflare.com/ko-kr/">한국어</a>
* <a href="https://blog.cloudflare.com/zh-tw/">繁體中文</a>
* <a href="https://blog.cloudflare.com/zh-cn/">简体中文</a>
* <a href="https://blog.cloudflare.com/pt-br/">Português</a>
* <a href="https://blog.cloudflare.com/ru-ru/">Русский</a>
* <a href="https://blog.cloudflare.com/id-id/">Bahasa Indonesia</a>
* <a href="https://blog.cloudflare.com/th-th/">ภาษาไทย</a>
* <a href="https://blog.cloudflare.com/vi-vn/">Tiếng Việt</a>
* <a href="https://blog.cloudflare.com/pl-pl/">Polski</a>
* <a href="https://blog.cloudflare.com/ar-ar/">العربية</a>
* <a href="https://blog.cloudflare.com/he-il/">עברית</a>
* <a href="https://blog.cloudflare.com/sv-se/">Svenska</a>
* <a href="https://blog.cloudflare.com/nl-nl/">Nederlands</a>
* <a href="https://blog.cloudflare.com/tr-tr/">Türkçe</a>

</details>

LightDark

```json
{"@context":"https://schema.org","@type":"BlogPosting","@id":"https://blog.cloudflare.com/markdown-for-agents/#article","headline":"Introducing Markdown for Agents","description":"The way content is discovered online is shifting, from traditional search engines to AI agents that need structured data from a Web built for humans. It’s time to consider not just human visitors, but start to treat agents as first-class citizens. Markdown for Agents automatically converts any HTML page requested from our network to markdown.","image":"https://blog.cloudflare.com/_emdash/api/media/file/01KW480AZH1B9GEE76F8D7YA9H.png","url":"https://blog.cloudflare.com/markdown-for-agents/","datePublished":"2026-02-12T14:03:00.000Z","dateModified":"2026-07-15T14:30:36.961Z","publisher":{"@type":"Organization","@id":"https://blog.cloudflare.com/#organization","name":"Cloudflare Blog"},"mainEntityOfPage":{"@type":"WebPage","@id":"https://blog.cloudflare.com/markdown-for-agents/"}}
```