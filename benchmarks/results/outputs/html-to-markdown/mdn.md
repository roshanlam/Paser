---
canonical: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control
meta-description: The HTTP Cache-Control header holds directives (instructions) in both requests and responses that control caching in browsers and shared caches (e.g., Proxies, CDNs).
meta-og:description: The HTTP Cache-Control header holds directives (instructions) in both requests and responses that control caching in browsers and shared caches (e.g., Proxies, CDNs).
meta-og:image: https://developer.mozilla.org/mdn-social-image.46ac2375.png
meta-og:image:alt: The MDN logo
meta-og:image:height: "1024"
meta-og:image:type: image/png
meta-og:image:width: "1024"
meta-og:locale: en_US
meta-og:site_name: MDN Web Docs
meta-og:title: Cache-Control header - HTTP | MDN
meta-og:url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control
meta-twitter:card: summary
meta-twitter:creator: MozDevNet
meta-viewport: width=device-width, initial-scale=1.0
title: Cache-Control header - HTTP | MDN
---

- [Skip to main content](#content)
- [Skip to search](#mdn-search)

# Cache-Control header

**Baseline**

**Widely available**

This feature is well established and works across many devices and browser versions. It’s been available across browsers since July 2015.

- [See full compatibility](#browser_compatibility)
- [Learn more](/en-US/docs/Glossary/Baseline/Compatibility)

The HTTP **`Cache-Control`** header holds *directives* (instructions) in both requests and responses that control [caching](/en-US/docs/Web/HTTP/Guides/Caching) in browsers and shared caches (e.g., Proxies, CDNs).

| Header type                                                                             | [Request header](/en-US/docs/Glossary/Request_header), [Response header](/en-US/docs/Glossary/Response_header) |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| [Forbidden request header](/en-US/docs/Glossary/Forbidden_request_header)               | No                                                                                                             |
| [CORS-safelisted response header](/en-US/docs/Glossary/CORS-safelisted_response_header) | Yes                                                                                                            |

## [Syntax](#syntax)

http

```
Cache-Control: <directive>, <directive>, ...
```

Cache directives follow these rules:

- Caching directives are case-insensitive. However, lowercase is recommended because some implementations do not recognize uppercase directives.
- Multiple directives are permitted and must be comma-separated (e.g., `Cache-control: max-age=180, public`).
- Some directives have an optional argument. When an argument is provided, it is separated from the directive name by an equals symbol (`=`). Typically, arguments for the directives are integers and are therefore not enclosed in quote characters (e.g., `Cache-control: max-age=12`).

### [Cache directives](#cache_directives)

The following table lists the standard `Cache-Control` directives:

| Request                               | Response                                            |
| ------------------------------------- | --------------------------------------------------- |
| [`max-age`](#max-age_2)               | [`max-age`](#max-age)                               |
| [`max-stale`](#max-stale)             | -                                                   |
| [`min-fresh`](#min-fresh)             | -                                                   |
| -                                     | [`s-maxage`](#s-maxage)                             |
| [`no-cache`](#no-cache_2)             | [`no-cache`](#no-cache)                             |
| [`no-store`](#no-store_2)             | [`no-store`](#no-store)                             |
| [`no-transform`](#no-transform_2)     | [`no-transform`](#no-transform)                     |
| [`only-if-cached`](#only-if-cached)   | -                                                   |
| -                                     | [`must-revalidate`](#must-revalidate)               |
| -                                     | [`proxy-revalidate`](#proxy-revalidate)             |
| -                                     | [`must-understand`](#must-understand)               |
| -                                     | [`private`](#private)                               |
| -                                     | [`public`](#public)                                 |
| -                                     | [`immutable`](#immutable)                           |
| -                                     | [`stale-while-revalidate`](#stale-while-revalidate) |
| [`stale-if-error`](#stale-if-error_2) | [`stale-if-error`](#stale-if-error)                 |

Note: Check the [compatibility table](#browser_compatibility) for their support; user agents that don't recognize them should ignore them.

## [Vocabulary](#vocabulary)

This section defines the terms used in this document, some of which are from the specification.

[(HTTP) cache](#http_cache)

Implementation that holds requests and responses for reusing in subsequent requests. It can be either a shared cache or a private cache.

[Shared cache](#shared_cache)

Cache that exists between the origin server and clients (e.g., Proxy, CDN). It stores a single response and reuses it with multiple users — so developers should avoid storing personalized contents to be cached in the shared cache.

[Private cache](#private_cache)

Cache that exists in the client. It is also called *local cache* or *browser cache*. It can store and reuse personalized content for a single user.

[Store response](#store_response)

Store a response in caches when the response is cacheable. However, the cached response is not always reused as-is. (Usually, "cache" means storing a response.)

[Reuse response](#reuse_response)

Reuse cached responses for subsequent requests.

[Revalidate response](#revalidate_response)

Ask the origin server whether or not the stored response is still [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age). Usually, the revalidation is done through a conditional request.

[Fresh response](#fresh_response)

Indicates that the response is [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age). This usually means the response can be reused for subsequent requests, depending on request directives.

[Stale response](#stale_response)

Indicates that the response is a [stale response](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age). This usually means the response can't be reused as-is. Cache storage isn't required to remove stale responses immediately because revalidation could change the response from being stale to being [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) again.

[Age](#age)

The time since a response was generated. It is a criterion for whether a response is [fresh or stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age).

## [Directives](#directives)

This section lists directives that affect caching — both response directives and request directives.

### [Response Directives](#response_directives)

#### `max-age`

The `max-age=N` response directive indicates that the response remains [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) until *N* seconds after the response is generated.

http

```
Cache-Control: max-age=604800
```

Indicates that caches can store this response and reuse it for subsequent requests while it's [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age).

Note that `max-age` is not the elapsed time since the response was received; it is the elapsed time since the response was generated on the origin server.
So if the other cache(s) — on the network route taken by the response — store the response for 100 seconds (indicated using the `Age` response header field), the browser cache would deduct 100 seconds from its [freshness lifetime](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age).

If the `max-age` value is negative (for example, `-1`) or isn't an integer (for example, `3599.99`), then the caching behavior is unspecified. Caches are encouraged to treat the value as if it were `0` (this is noted in the [Calculating Freshness Lifetime](https://httpwg.org/specs/rfc9111.html#calculating.freshness.lifetime "External link (opens in new tab)") section of the HTTP specification).

http

```
Cache-Control: max-age=604800
Age: 100
```

#### `s-maxage`

The `s-maxage` response directive indicates how long the response remains [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) in a shared cache.
The `s-maxage` directive is ignored by private caches, and overrides the value specified by the `max-age` directive or the `Expires` header for shared caches, if they are present.

http

```
Cache-Control: s-maxage=604800
```

#### `no-cache`

The `no-cache` response directive indicates that the response can be stored in caches, but the response must be validated with the origin server before each reuse, even when the cache is disconnected from the origin server.

http

```
Cache-Control: no-cache
```

If you want caches to always check for content updates while reusing stored content, `no-cache` is the directive to use. It does this by requiring caches to revalidate each request with the origin server.

Note that `no-cache` does not mean "don't cache". `no-cache` allows caches to store a response but requires them to revalidate it before reuse. If the sense of "don't cache" that you want is actually "don't store", then `no-store` is the directive to use.

**Note:** The `no-cache` directive does not guarantee revalidation for history navigations — such as those made using the `Back` button.
If the back/forward cache ([bfcache](/en-US/docs/Glossary/bfcache)) is used, the browser restores a snapshot of the page without revalidating.
Even when bfcache is not used, the browser may still serve the cached response without revalidating.
This is [allowed by the specification](https://httpwg.org/specs/rfc7234.html#history.lists "External link (opens in new tab)") because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

#### `must-revalidate`

The `must-revalidate` response directive indicates that the response can be stored in caches and can be reused while [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age). If the response becomes [stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age), it must be validated with the origin server before reuse.

Typically, `must-revalidate` is used with `max-age`.

http

```
Cache-Control: max-age=604800, must-revalidate
```

HTTP allows caches to reuse [stale responses](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) when they are disconnected from the origin server. `must-revalidate` is a way to prevent this from happening - either the stored response is revalidated with the origin server or a 504 (Gateway Timeout) response is generated.

**Note:** The `must-revalidate` directive does not guarantee revalidation for history navigations — such as those made using the `Back` button.
If the back/forward cache ([bfcache](/en-US/docs/Glossary/bfcache)) is used, the browser restores a snapshot of the page without revalidating.
Even when bfcache is not used, the browser may still serve the cached response without revalidating.
This is [allowed by the specification](https://httpwg.org/specs/rfc7234.html#history.lists "External link (opens in new tab)") because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

#### `proxy-revalidate`

The `proxy-revalidate` response directive is the equivalent of `must-revalidate`, but specifically for shared caches only.

#### `no-store`

The `no-store` response directive indicates that any caches of any kind (private or shared) should not store this response.

http

```
Cache-Control: no-store
```

#### `private`

The `private` response directive indicates that the response can be stored only in a private cache (e.g., local caches in browsers).

http

```
Cache-Control: private
```

You should add the `private` directive for user-personalized content, especially for responses received after login and for sessions managed via cookies.

If you forget to add `private` to a response with personalized content, then that response can be stored in a shared cache and end up being reused for multiple users, which can cause personal information to leak.

You should also set `private` on responses that include a [Content Security Policy (CSP) nonce](/en-US/docs/Web/HTTP/Guides/CSP#nonces). Because shared caches do not automatically avoid caching responses with nonces, omitting `private` can cause the same nonce to be served to multiple users, weakening XSS protection.

#### `public`

The `public` response directive indicates that the response can be stored in a shared cache. Responses for requests with `Authorization` header fields must not be stored in a shared cache; however, the `public` directive will cause such responses to be stored in a shared cache.

http

```
Cache-Control: public
```

In general, when pages are under Basic Auth or Digest Auth, the browser sends requests with the `Authorization` header. This means that the response is access-controlled for restricted users (who have accounts), and it's fundamentally not shared-cacheable, even if it has `max-age`.

You can use the `public` directive to unlock that restriction.

http

```
Cache-Control: public, max-age=604800
```

Note that `s-maxage` or `must-revalidate` also unlock that restriction.

If a request doesn't have an `Authorization` header, or you are already using `s-maxage` or `must-revalidate` in the response, then you don't need to use `public`.

#### `must-understand`

The `must-understand` response directive indicates that a cache should store the response only if it understands the requirements for caching based on status code.

`must-understand` should be coupled with `no-store` for fallback behavior.

http

```
Cache-Control: must-understand, no-store
```

If a cache doesn't support `must-understand`, it will be ignored. If `no-store` is also present, the response isn't stored.

If a cache supports `must-understand`, it stores the response with an understanding of cache requirements based on its status code.

#### `no-transform`

Some intermediaries transform content for various reasons. For example, some convert images to reduce transfer size. In some cases, this is undesirable for the content provider.

`no-transform` indicates that any intermediary (regardless of whether it implements a cache) shouldn't transform the response contents.

#### `immutable`

The `immutable` response directive indicates that the response will not be updated while it's [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age).

http

```
Cache-Control: public, max-age=604800, immutable
```

A modern best practice for static resources is to include version/hashes in their URLs, while never modifying the resources — but instead, when necessary, *updating* the resources with newer versions that have new version-numbers/hashes, so that their URLs are different. That's called the **cache-busting** pattern.

html

```
<script src="https://example.com/react.0.0.0.js"></script>
```

When a user reloads the browser, the browser will send conditional requests for validating to the origin server. But it's not necessary to revalidate those kinds of static resources even when a user reloads the browser, because they're never modified. `immutable` tells a cache that the response is immutable while it's [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) and avoids those kinds of unnecessary conditional requests to the server.

When you use a cache-busting pattern for resources and apply them to a long `max-age`, you can also add `immutable` to avoid revalidation.

#### `stale-while-revalidate`

The `stale-while-revalidate` response directive indicates that the cache could reuse a stale response while it revalidates it to a cache.

http

```
Cache-Control: max-age=604800, stale-while-revalidate=86400
```

In the example above, the response is [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) for 7 days (604800s).
After 7 days it becomes [stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age), but the cache is allowed to reuse it for any requests that are made in the following day (86400s), provided that they revalidate the response in the background.

Revalidation will make the cache be [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) again, so it appears to clients that it was always [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) during that period — effectively hiding the latency penalty of revalidation from them.

If no request happened during that period, the cache became [stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) and the next request will revalidate normally.

#### `stale-if-error`

The `stale-if-error` response directive indicates that the cache can reuse a [stale response](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) when an upstream server generates an error, or when the error is generated locally. Here, an error is considered any response with a status code of 500, 502, 503, or 504.

http

```
Cache-Control: max-age=604800, stale-if-error=86400
```

In the example above, the response is [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) for 7 days (604800s). Afterwards, it becomes [stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age), but can be used for an extra 1 day (86400s) when an error is encountered.

After the stale-if-error period passes, the client will receive any error generated.

### [Request Directives](#request_directives)

#### `no-cache`

The `no-cache` request directive asks caches to validate the response with the origin server before reuse.

http

```
Cache-Control: no-cache
```

`no-cache` allows clients to request the most up-to-date response even if the cache has a [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) response.

Browsers usually add `no-cache` to requests when users are **force reloading** a page.

#### `no-store`

The `no-store` request directive allows a client to request that caches refrain from storing the request and corresponding response — even if the origin server's response could be stored.

http

```
Cache-Control: no-store
```

#### `max-age`

The `max-age=N` request directive indicates that the client allows a stored response that is generated on the origin server within *N* seconds — where *N* may be any non-negative integer (including `0`).

http

```
Cache-Control: max-age=10800
```

In the case above, if the response with `Cache-Control: max-age=10800` was generated more than 3 hours ago (calculated from `max-age` and the `Age` header), the cache couldn't reuse that response.

Many browsers use this directive for **reloading**, as explained below.

http

```
Cache-Control: max-age=0
```

`max-age=0` is a workaround for `no-cache`, because many old (HTTP/1.0) cache implementations don't support `no-cache`. Recently browsers are still using `max-age=0` in "reloading" — for backward compatibility — and alternatively using `no-cache` to cause a "force reloading".

If the `max-age` value is negative (for example, `-1`) or isn't an integer (for example, `3599.99`), then the caching behavior is unspecified. Caches are encouraged to treat the value as if it were `0`.

**Note:** The `max-age` directive does not guarantee revalidation for history navigations — such as those made using the `Back` button.
If the back/forward cache ([bfcache](/en-US/docs/Glossary/bfcache)) is used, the browser restores a snapshot of the page without revalidating.
Even when bfcache is not used, the browser may still serve the cached response without revalidating.
This is [allowed by the specification](https://httpwg.org/specs/rfc7234.html#history.lists "External link (opens in new tab)") because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

#### `max-stale`

The `max-stale=N` request directive indicates that the client allows a stored response that is [stale](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) within *N* seconds.
If no *N* value is specified, the client will accept a stale response of any age.

http

```
Cache-Control: max-stale=3600
```

For example, a request with the header above indicates that the browser will accept a stale response from the cache that has expired within the last hour.

Clients can use this header when the origin server is down or too slow and can accept cached responses from caches even if they are a bit old.

Note that the major browsers do not support requests with `max-stale`.

#### `min-fresh`

The `min-fresh=N` request directive indicates that the client allows a stored response that is [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) for at least *N* seconds.

http

```
Cache-Control: min-fresh=600
```

In the case above, if the response with `Cache-Control: max-age=3600` was stored in caches 51 minutes ago, the cache couldn't reuse that response.

Clients can use this header when the user requires the response to not only be [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age), but also requires that it won't be updated for a period of time.

Note that the major browsers do not support requests with `min-fresh`.

#### `no-transform`

Same meaning that `no-transform` has for a response, but for a request instead.

#### `only-if-cached`

The client indicates that an already-cached response should be returned. If a cache has a stored response, even a stale one, it will be returned. If no cached response is available, a [504 Gateway Timeout](/en-US/docs/Web/HTTP/Reference/Status/504) response will be returned.

#### `stale-if-error`

The `stale-if-error` request directive indicates that the browser is interested in receiving stale content on error from any intermediate server for a particular origin.
This is not supported by any browser (see [Browser compatibility](#browser_compatibility)).

## [Use Cases](#use_cases)

### [Preventing storing](#preventing_storing)

If you don't want a response stored in caches, use the `no-store` directive.

http

```
Cache-Control: no-store
```

Note that `no-cache` means "it can be stored but don't reuse before validating" — so it's not for preventing a response from being stored.

http

```
Cache-Control: no-cache
```

In theory, if directives are conflicted, the most restrictive directive should be honored. So the example below is basically meaningless because `private`, `no-cache`, `max-age=0` and `must-revalidate` conflict with `no-store`.

http

```
# conflicted
Cache-Control: private, no-cache, no-store, max-age=0, must-revalidate

# equivalent to
Cache-Control: no-store
```

### [Caching static assets with "cache busting"](#caching_static_assets_with_cache_busting)

When you build static assets with versioning/hashing mechanisms, adding a version/hash to the filename or query string is a good way to manage caching.

For example:

html

```
<!-- index.html -->
<script src="/assets/react.min.js"></script>
<img src="/assets/hero.png" width="900" height="400" />
```

The React library version will change when you update the library, and `hero.png` will also change when you edit the picture. So those are hard to store in a cache with `max-age`.

In such a case, you could address the caching needs by using a specific, numbered version of the library, and including the hash of the picture in its URL.

html

```
<!-- index.html -->
<script src="/assets/react.0.0.0min.js"></script>
<img src="/assets/hero.png?hash=deadbeef" width="900" height="400" />
```

You can add a long `max-age` value and `immutable` because the content will never change.

http

```
# /assets/*
Cache-Control: max-age=31536000, immutable
```

When you update the library or edit the picture, new content should have a new URL, and caches aren't reused. That is called the "cache busting" pattern.

Use a `no-cache` to make sure that the HTML response itself is not cached. `no-cache` could cause revalidation, and the client will correctly receive a new version of the HTML response and static assets.

http

```
# /index.html
Cache-Control: no-cache
```

Note: If `index.html` is controlled under Basic Authentication or Digest Authentication, files under `/assets` are not stored in the shared cache. If `/assets/` files are suitable for storing in a shared cache, you also need one of `public`, `s-maxage` or `must-revalidate`.

### [Up-to-date contents always](#up-to-date_contents_always)

For content that's generated dynamically, or that's static but updated often, you want a user to always receive the most up-to-date version.

If you don't add a `Cache-Control` header because the response is not intended to be cached, that could cause an unexpected result. Cache storage is allowed to cache it heuristically — so if you have any requirements on caching, you should always indicate them explicitly, in the `Cache-Control` header.

Adding `no-cache` to the response causes revalidation to the server, so you can serve a [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) response every time — or if the client already has a new one, just respond `304 Not Modified`.

http

```
Cache-Control: no-cache
```

Most HTTP/1.0 caches don't support `no-cache` directives, so historically `max-age=0` was used as a workaround. But only `max-age=0` could cause a [stale response](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) to be reused when caches disconnected from the origin server. `must-revalidate` addresses that. That's why the example below is equivalent to `no-cache`.

http

```
Cache-Control: max-age=0, must-revalidate
```

But for now, you can simply use `no-cache` instead.

### [Clearing an already-stored cache](#clearing_an_already-stored_cache)

There are no cache directives for clearing already-stored responses from caches on *intermediate* servers.

Imagine that clients/caches store a [fresh](/en-US/docs/Web/HTTP/Guides/Caching#fresh_and_stale_based_on_age) response for a path, with no request flight to the server. There is nothing a server could do to that path.

[`Clear-Site-Data: cache`](/en-US/docs/Web/HTTP/Reference/Headers/Clear-Site-Data#cache) can be used to clear every stored response for a site in the browser cache, so use this with care.
Note that this will not affect shared or intermediate caches.

## [Specifications](#specifications)

| Specification                                                                                                                                   |
| ----------------------------------------------------------------------------------------------------------------------------------------------- |
| [HTTP Caching # field.cache-control](https://httpwg.org/specs/rfc9111.html#field.cache-control)                                                 |
| [HTTP Immutable Responses # the-immutable-cache-control-extension](https://httpwg.org/specs/rfc8246.html#the-immutable-cache-control-extension) |

## [Browser compatibility](#browser_compatibility)

## [See also](#see_also)

- [HTTP caching](/en-US/docs/Web/HTTP/Guides/Caching)
- [Caching Tutorial for Web Authors and Webmasters](https://mnot.net/cache_docs/ "External link (opens in new tab)")
- [Caching best practices & max-age gotchas](https://jakearchibald.com/2016/caching-best-practices/ "External link (opens in new tab)")
- [Cache-Control for Civilians](https://csswizardry.com/2019/03/cache-control-for-civilians/ "External link (opens in new tab)")
- [RFC 9111 – HTTP Caching](https://httpwg.org/specs/rfc9111.html "External link (opens in new tab)")
- [RFC 5861 – HTTP Cache-Control Extensions for Stale Content](https://httpwg.org/specs/rfc5861.html "External link (opens in new tab)")
- [RFC 8246 – HTTP Immutable Responses](https://httpwg.org/specs/rfc8246.html "External link (opens in new tab)")

![](data:image/svg+xml;base64,PHN2ZyBmaWxsPSJub25lIiBoZWlnaHQ9IjE2MiIgdmlld0JveD0iMCAwIDE2MiAxNjIiIHdpZHRoPSIxNjIiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PG1hc2sgZmlsbD0iI2ZmZiIgaWQ9ImIiPjxwYXRoIGQ9Ik05Ny4yMDMgNDcuMDRjOC4xMTMtNy44ODYgMTguMDA0LTEzLjg3MSAyOC45MDYtMTcuNDkyYTc4IDc4IDAgMCAxIDMzLjk2OS0zLjM5YzExLjQ0MyAxLjM5IDIyLjQwMSA1LjI5NSAzMi4wMjQgMTEuNDExczE3LjY1NiAxNC4yOCAyMy40NzYgMjMuODZjNS44MTkgOS41NzkgOS4yNjkgMjAuMzE4IDEwLjA4MyAzMS4zODVhNjkuODUgNjkuODUgMCAwIDEtNS4zODcgMzIuNDRjLTQuMzU4IDEwLjI3Mi0xMS4xMTUgMTkuNDQzLTE5Ljc0NyAyNi44MDEtOC42MzIgNy4zNTktMTguOTA4IDEyLjcwOS0zMC4wMzQgMTUuNjM3bC02LjE3LTIxLjY5OGM3LjY2Ni0yLjAxNyAxNC43NDYtNS43MDMgMjAuNjk0LTEwLjc3MyA1Ljk0OC01LjA3MSAxMC42MDMtMTEuMzg5IDEzLjYwNi0xOC40NjdhNDguMTQgNDguMTQgMCAwIDAgMy43MTItMjIuMzUyYy0uNTYxLTcuNjI1LTIuOTM4LTE1LjAyNS02Ljk0OC0yMS42MjVzLTkuNTQ0LTEyLjIyNi0xNi4xNzUtMTYuNDQtMTQuMTgxLTYuOTA0LTIyLjA2NS03Ljg2M2E1My43NSA1My43NSAwIDAgMC0yMy40MDUgMi4zMzZjLTcuNTEzIDIuNDk1LTE0LjMyNyA2LjYyLTE5LjkxOCAxMi4wNTN6IiAvPjwvbWFzaz48cGF0aCBkPSJNOTcuMjAzIDQ3LjA0YzguMTEzLTcuODg2IDE4LjAwNC0xMy44NzEgMjguOTA2LTE3LjQ5MmE3OCA3OCAwIDAgMSAzMy45NjktMy4zOWMxMS40NDMgMS4zOSAyMi40MDEgNS4yOTUgMzIuMDI0IDExLjQxMXMxNy42NTYgMTQuMjggMjMuNDc2IDIzLjg2YzUuODE5IDkuNTc5IDkuMjY5IDIwLjMxOCAxMC4wODMgMzEuMzg1YTY5Ljg1IDY5Ljg1IDAgMCAxLTUuMzg3IDMyLjQ0Yy00LjM1OCAxMC4yNzItMTEuMTE1IDE5LjQ0My0xOS43NDcgMjYuODAxLTguNjMyIDcuMzU5LTE4LjkwOCAxMi43MDktMzAuMDM0IDE1LjYzN2wtNi4xNy0yMS42OThjNy42NjYtMi4wMTcgMTQuNzQ2LTUuNzAzIDIwLjY5NC0xMC43NzMgNS45NDgtNS4wNzEgMTAuNjAzLTExLjM4OSAxMy42MDYtMTguNDY3YTQ4LjE0IDQ4LjE0IDAgMCAwIDMuNzEyLTIyLjM1MmMtLjU2MS03LjYyNS0yLjkzOC0xNS4wMjUtNi45NDgtMjEuNjI1cy05LjU0NC0xMi4yMjYtMTYuMTc1LTE2LjQ0LTE0LjE4MS02LjkwNC0yMi4wNjUtNy44NjNhNTMuNzUgNTMuNzUgMCAwIDAtMjMuNDA1IDIuMzM2Yy03LjUxMyAyLjQ5NS0xNC4zMjcgNi42Mi0xOS45MTggMTIuMDUzeiIgbWFzaz0idXJsKCNiKSIgc3Ryb2tlPSJ1cmwoI2EpIiBzdHJva2UtZGFzaGFycmF5PSI2LCA2IiBzdHJva2Utd2lkdGg9IjIiIHN0eWxlPSJzdHJva2U6dXJsKCNhKSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoLTYzLjk5MiAtMjUuNTg3KSIgLz48ZWxsaXBzZSBjeD0iOC4wNjYiIGN5PSIxMTEuNTk3IiBmaWxsPSJjdXJyZW50Q29sb3IiIHJ4PSI1My42NzciIHJ5PSI1My42OTkiIHRyYW5zZm9ybT0ibWF0cml4KC43MTcwNyAtLjY5NyAuNzI0MyAuNjg5NSAwIDApIiAvPjxnIGNsaXAtcGF0aD0idXJsKCNjKSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoLTYzLjk5MiAtMjUuNTg3KSI+PHBhdGggZD0ibTE0NC4yNTYgMTM3LjM3OSAzMi45MDYgMTIuNDM0YTQuNDEgNC40MSAwIDAgMSAyLjU1OSA1LjY2N2wtOS4zMjYgMjQuNjc5YTQuNDEgNC40MSAwIDAgMS01LjY2NyAyLjU1OWwtOC4yMjYtMy4xMDgtMi4zMzIgNi4xN2MtLjQ2NiAxLjIzMy0uMzc1IDEuODgzLTEuNjA5IDEuNDE3bC0yLjI1My0uNTI3Yy0uNDExLS4xNTUtLjk1LS41OTQtMS4yMDYtMS4xNjFsLTQuNzM0LTEwLjQ4NC0xMi41NDUtNC43NDFhNC40MSA0LjQxIDAgMCAxLTIuNTU5LTUuNjY3bDkuMzI1LTI0LjY3OWE0LjQxIDQuNDEgMCAwIDEgNS42NjctMi41NTltOS45NjEgMjkuNjE3IDguMjI3IDMuMTA4IDMuMjY0LTguNjM4LS40OTgtNi43NjgtNC4xMTMtMS41NTUuNTQ4IDcuMjU4LTQuMzE5LTEuNjMyem0tMTIuMzM5LTQuNjYzIDguMjI2IDMuMTA4IDMuMjY0LTguNjM3LS40OTgtNi43NjktNC4xMTMtMS41NTQuNTQ4IDcuMjU3LTQuMzE5LTEuNjMyeiIgZmlsbD0iIzlhYmZmNSIgLz48L2c+PGcgY2xpcC1wYXRoPSJ1cmwoI2QpIiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgtNjMuOTkyIC0yNS41ODcpIj48cGF0aCBkPSJNMTM1LjM1IDYwLjEzNiA4Ni42NyA0MS42NTRjLTMuMzQ2LTEuMjctNy4xMjQuNDI4LTguMzk0IDMuNzc1TDY0LjQxNCA4MS45MzhjLTEuMjcgMy4zNDcuNDI4IDcuMTI1IDMuNzc0IDguMzk1bDEyLjE3IDQuNjItMy40NjUgOS4xMjhjLS42OTMgMS44MjYtMS40MzIgMi40NTcuMzk0IDMuMTVsMy4wMTQgMS42MjVjLjYwOS4yMzEgMS42MzcuMjc0IDIuNDc3LS4xMDRsMTUuNTMtNi45ODMgMTguNTYgNy4wNDdjMy4zNDYgMS4yNyA3LjEyNC0uNDI4IDguMzk1LTMuNzc1bDEzLjg2Mi0zNi41MWMxLjI3LTMuMzQ2LS40MjgtNy4xMjQtMy43NzUtOC4zOTVNOTUuMjYxIDgzLjIwN2wtMTIuMTctNC42MiA0Ljg1Mi0xMi43NzkgNy4xOS03LjAxNyA2LjA4NSAyLjMxLTcuNzI1IDcuNTEgNi4zODkgMi40MjZ6bTE4LjI1NSA2LjkzLTEyLjE3LTQuNjIgNC44NTItMTIuNzc4IDcuMTg5LTcuMDE3IDYuMDg1IDIuMzEtNy43MjUgNy41MSA2LjM5IDIuNDI2eiIgZmlsbD0iIzgxYjBmMyIgLz48L2c+PGRlZnM+PGNsaXBwYXRoIGlkPSJjIj48cGF0aCBkPSJtMTk4LjYzOCAxNDYuNTg2LTY1LjA1Ni0yNC41ODMtMjQuNTgzIDY1LjA1NyA2NS4wNTYgMjQuNTgyeiIgZmlsbD0iI2ZmZiIgLz48L2NsaXBwYXRoPjxjbGlwcGF0aCBpZD0iZCI+PHBhdGggZD0ibTY2LjQzOCAxNC4wNTUgOTYuMjQyIDM2LjU0LTM2LjU0IDk2LjI0My05Ni4yNDMtMzYuNTR6IiBmaWxsPSIjZmZmIiAvPjwvY2xpcHBhdGg+PGxpbmVhcmdyYWRpZW50IGdyYWRpZW50VW5pdHM9InVzZXJTcGFjZU9uVXNlIiBpZD0iYSIgeDE9Ijk3LjIwMyIgeDI9IjE5OS45OTUiIHkxPSI0Ny4wNCIgeTI9IjE1Mi43OTMiPjxzdG9wIHN0b3AtY29sb3I9IiMwODZkZmMiIC8+PHN0b3Agb2Zmc2V0PSIuMjQ2IiBzdG9wLWNvbG9yPSIjMmM4MWZhIiAvPjxzdG9wIG9mZnNldD0iLjUxNiIgc3RvcC1jb2xvcj0iIzU0OTdmOCIgLz48c3RvcCBvZmZzZXQ9Ii44MjEiIHN0b3AtY29sb3I9IiM4MGIwZjYiIC8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjOWFiZmY1IiAvPjwvbGluZWFyZ3JhZGllbnQ+PC9kZWZzPjwvc3ZnPg==)

## Help improve MDN

[Learn how to contribute](/en-US/docs/MDN/Community/Getting_started)

This page was last modified on Dec 12, 2026 by [MDN contributors](/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control/contributors.txt).

[View this page on GitHub](https://github.com/mdn/content/blob/main/files/en-us/web/http/reference/headers/cache-control/index.md?plain=1 "Folder: en-us/web/http/reference/headers/cache-control (Opens in a new tab)") • [Report a problem with this content](https://github.com/mdn/content/issues/new?template=page-report.yml&mdn-url=https%3A%2F%2Fdeveloper.mozilla.org%2Fen-US%2Fdocs%2FWeb%2FHTTP%2FReference%2FHeaders%2FCache-Control&metadata=%3C%21--+Do+not+make+changes+below+this+line+--%3E%0A%3Cdetails%3E%0A%3Csummary%3EPage+report+details%3C%2Fsummary%3E%0A%0A*+Folder%3A+%60en-us%2Fweb%2Fhttp%2Freference%2Fheaders%2Fcache-control%60%0A*+MDN+URL%3A+https%3A%2F%2Fdeveloper.mozilla.org%2Fen-US%2Fdocs%2FWeb%2FHTTP%2FReference%2FHeaders%2FCache-Control%0A*+GitHub+URL%3A+https%3A%2F%2Fgithub.com%2Fmdn%2Fcontent%2Fblob%2Fmain%2Ffiles%2Fen-us%2Fweb%2Fhttp%2Freference%2Fheaders%2Fcache-control%2Findex.md%0A*+Last+commit%3A+https%3A%2F%2Fgithub.com%2Fmdn%2Fcontent%2Fcommit%2F4c2dd661f375a02207fb78c49b876193224b400b%0A*+Document+last+modified%3A+2026-12-12T20%3A58%3A49.000Z%0A%0A%3C%2Fdetails%3E "This will take you to GitHub to file a new issue.")

[![MDN](data:image/svg+xml;base64,PHN2ZyBoZWlnaHQ9IjI0IiB2aWV3Qm94PSIwIDAgODMgMjQiIHdpZHRoPSI4MyIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48dGl0bGU+TUROPC90aXRsZT48cGF0aCBkPSJNOS40IDAgMi44MSAyMS4xN0guMTJMNi42OSAwem0yLjM4IDB2MjEuMTdIOS40VjBoMi40Wm05LjI3IDAtNi41NiAyMS4xN0gxMS44TDE4LjM2IDB6bTIuMzkgMHYyMS4xN2gtMi40VjB6bTIyLjExIDE2LjgzaC0zLjkzdi0xLjI3aC44N3YtMy42M2MwLS44NS0uMTYtMS40NS0uNDgtMS44MmExLjY1IDEuNjUgMCAwIDAtMS4zLS41MmMtLjc0IDAtMS4zLjI1LTEuNjYuNzhhMyAzIDAgMCAwLS41OCAxLjU4djMuNTloMS4zOHYxLjI2aC0zLjkzdi0xLjI2aC44N3YtMy42YzAtLjg4LS4xNi0xLjQ4LS40OC0xLjgzYTEuNyAxLjcgMCAwIDAtMS4yOS0uNTIgMS45MyAxLjkzIDAgMCAwLTEuNjUuNzUgMi44NSAyLjg1IDAgMCAwLS41OCAxLjZ2My42MmgxLjU5djEuMjdoLTQuNjR2LTEuMjdoMS4zN1Y5Ljc1aC0xLjRWOC40NmgzLjA4djEuNDdjLjI4LS40OC42Mi0uODcgMS4wOC0xLjJhMyAzIDAgMCAxIDEuNjgtLjQ1Yy42NyAwIDEuMjIuMTYgMS43My40OC41LjMyLjg1LjggMS4wMyAxLjQ3LjI1LS41Ny42Mi0xLjAzIDEuMTMtMS40LjUtLjM3IDEuMS0uNTUgMS44MS0uNTUuOCAwIDEuNS4yNSAyLjA1Ljc1LjU1LjUxLjg1IDEuMy44NSAyLjM1djQuMThoMS40em05Ljc3IDBINTIuM3YtMS42NmMtLjI3LjUxLS42Ni45NS0xLjEzIDEuMjktLjU2LjQtMS4yMy41OS0xLjkuNTUtMS4xMSAwLTItLjM3LTIuNjctMS4xMmE0LjQgNC40IDAgMCAxLTEtMy4wNmMwLTEuMTUuMy0yLjIuOTMtMy4xNS42LS45NCAxLjU4LTEuNDMgMi45NC0xLjQzczIuMjUuNSAyLjgzIDEuNVY1LjIyaC0yVjMuOTNoMy42M3YxMS42M2gxLjM4djEuMjdabS0zLjA2LTMuODZ2LTEuMDJhMi4yOCAyLjI4IDAgMCAwLS43My0xLjY3IDIuNCAyLjQgMCAwIDAtMS42Ni0uNjUgMi4xOCAyLjE4IDAgMCAwLTEuODguOSAzLjYzIDMuNjMgMCAwIDAtLjY1IDIuMmMwIC45NS4yMyAxLjY4LjcgMi4xOS40NS41IDEuMDMuNzYgMS43Ljc2LjczIDAgMS4zMy0uMyAxLjc5LS44OC40OC0uNi43MS0xLjIxLjczLTEuODNtMTQuMTQgMy44NmgtNC40M3YtMS4yN2gxLjM3di0zLjYzYzAtLjg1LS4xNi0xLjQ1LS41LTEuODJhMS42OCAxLjY4IDAgMCAwLTEuMzEtLjUyYy0uNzEgMC0xLjI5LjIzLTEuNy42OWEyLjUyIDIuNTIgMCAwIDAtLjY3IDEuNnYzLjY2aDEuMzh2MS4yNkg1Ni4xdi0xLjI2aDEuMzh2LTUuOGgtMS40MlY4LjQ3aDMuMTJWOS45Yy42LTEuMDYgMS41Ny0xLjYgMi45Mi0xLjYuODMgMCAxLjU0LjI2IDIuMTIuNzcuNTcuNS44NSAxLjI4Ljg1IDIuMzR2NC4xOWgxLjM4djEuMjRoLS4wNVptMS4zMSA1LjE1SDgzVjI0SDY3LjcxeiIgLz48L3N2Zz4=)](/)

Your blueprint for a better internet.

- [MDN on GitHub](https://github.com/mdn/)
- [MDN on Bluesky](https://bsky.app/profile/developer.mozilla.org)
- [MDN on X](https://x.com/mozdevnet)
- [MDN on Mastodon](https://mastodon.social/@mdn)
- [MDN blog RSS feed](/en-US/blog/rss.xml)

MDN

- [About](/en-US/about)
- [Blog](/en-US/blog/)
- [Mozilla careers](https://www.mozilla.org/en-US/careers/listings/)
- [Advertise with us](/en-US/advertising)
- [MDN Plus](/en-US/plus)
- [Product help](https://support.mozilla.org/products/mdn-plus)

Contribute

- [MDN Community](/en-US/community)
- [Community resources](/en-US/docs/MDN/Community)
- [Writing guidelines](/en-US/docs/MDN/Writing_guidelines)
- [MDN Discord](/discord)
- [MDN on GitHub](https://github.com/mdn)

Developers

- [Web technologies](/en-US/docs/Web)
- [Learn web development](/en-US/docs/Learn_web_development)
- [Guides](/en-US/docs/MDN/Guides)
- [Tutorials](/en-US/docs/MDN/Tutorials)
- [Glossary](/en-US/docs/Glossary)
- [Hacks blog](https://hacks.mozilla.org/)

[![Mozilla](data:image/svg+xml;base64,PHN2ZyBoZWlnaHQ9IjMwIiB2aWV3Qm94PSIwIDAgMjU2IDYwIiB3aWR0aD0iMTI4IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciPjx0aXRsZT5Nb3ppbGxhPC90aXRsZT48cGF0aCBkPSJtMTMuMzIgMjIuMSA1LjEgMjQuM2gyLjFsNS4xLTI0LjNIMzkuM3YzNy4zNGgtNy4yNlYyOC40NmgtMi4xbC02Ljk2IDMwLjk4aC03LjAyTDkuMDIgMjguNDZoLTIuMXYzMUgtLjM1VjIyLjFoMTMuNjZabTQ1LjEyIDguNzRjOC43MyAwIDEzLjggNS4xNSAxMy44IDE0LjU3UzY3LjE0IDYwIDU4LjQ0IDYwYy04LjczIDAtMTMuOC01LjE3LTEzLjgtMTQuNTkgMC05LjQzIDUuMDctMTQuNTcgMTMuOC0xNC41N20wIDIzLjM0YzQuMSAwIDYuMTYtMi4xIDYuMTYtNi43M3YtNC4xMmMwLTQuNjItMi4wNi02LjczLTYuMTYtNi43M3MtNi4xNSAyLjEtNi4xNSA2LjczdjQuMTJjMCA0LjYzIDIuMDUgNi43MyA2LjE1IDYuNzNtMTcuNjgtLjE0IDE0LjgyLTE3LjI2SDc2LjMydi01LjQxaDIzLjMxdjUuNEw4NC44NCA1NC4wNWgxNS4wM3Y1LjRINzYuMTN2LTUuNDFabTI4LjA3LTIyLjY3aDEwLjd2MjguMDdoLTcuMjVWMzYuNzdoLTMuNDh2LTUuNHptMy40NC05LjI3aDcuMjZ2NS40aC03LjI1di01LjRabTEyLjYyIDBoMTAuNzJ2MzcuMzRoLTcuMjRWMjcuNWgtMy40OHptMTYuMDggMGgxMC43djM3LjM0aC03LjI1VjI3LjVoLTMuNDh2LTUuNHptMjcuOCA4Ljc0YzQuMjQgMCA3LjA4IDIuMDUgNy44NyA1LjYzaDIuMXYtNS4xaDguODh2NS40aC0zLjQ3djE3LjI4aDMuNDd2NS40aC00LjI1Yy0zIDAtNC42My0xLjYzLTQuNjMtNC42MnYtLjQ4SDE3MmMtLjc4IDMuNTgtMy42MyA1LjYzLTcuODggNS42My02LjY4IDAtMTEuNC01LjU5LTExLjQtMTQuNTggMC05IDQuNzItMTQuNTUgMTEuNC0xNC41NW0yLjIgMjMuMzRjNC4xIDAgNS45My0yLjEgNS45My02Ljczdi00LjEyYzAtNC42Mi0xLjgyLTYuNzMtNS45NC02LjczLTMuOTkgMC01LjkyIDIuMS01LjkyIDYuNzN2NC4xM2MwIDQuNjIgMS45MiA2LjcyIDUuOTMgNi43Mm00Ni4yOCA1LjI3aC03LjI2VjBoNy4yNnptNi4zLTI4LjQxaDMwLjh2LTIuMWwtMjAuNC03LjMydi01Ljg4bDIwLjQtNy4zM3YtMi4xaC0yNC4yN1YwaDMwLjc5djEybC0xNi42MiA1LjYzdjIuMTFsMTYuNjEgNS42NHYxMkgyMTguOXptMC0yNC43M2g2LjV2Ni41MmgtNi41eiIgLz48L3N2Zz4=)](https://www.mozilla.org/)

- [Website Privacy Notice](https://www.mozilla.org/privacy/websites/)
- [Telemetry Settings](https://www.mozilla.org/en-US/privacy/websites/data-preferences/)
- [Legal](https://www.mozilla.org/about/legal/terms/mozilla)
- [Community Participation Guidelines](https://www.mozilla.org/about/governance/policies/participation/)

Portions of this content are ©1998–2026 by individual mozilla.org contributors. Content available under [a Creative Commons license](/docs/MDN/Writing_guidelines/Attrib_copyright_license).
