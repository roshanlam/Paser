  * Skip to main content
  * Skip to search
      HTML

        HTML: Markup language

          HTML reference
            * Elements
            * Global attributes
            * Attributes
            * See all…
          HTML guides
            * Responsive images
            * HTML cheatsheet
            * Date & time formats
            * See all…
          Markup languages
            * SVG
            * MathML
            * XML
      CSS

        CSS: Styling language

          CSS reference
            * Properties
            * Selectors
            * At-rules
            * Values
            * See all…
          CSS guides
            * Box model
            * Animations
            * Flexbox
            * Colors
            * See all…
          Layout cookbook
            * Column layouts
            * Centering an element
            * Card component
            * See all…
      JavaScript JS

        JavaScript: Scripting language

          JS reference
            * Standard built-in objects
            * Expressions & operators
            * Statements & declarations
            * Functions
            * See all…
          JS guides
            * Control flow & error handling
            * Loops and iteration
            * Working with objects
            * Using classes
            * See all…
      Web APIs

        Web APIs: Programming interfaces

          Web API reference
            * File system API
            * Fetch API
            * Geolocation API
            * HTML DOM API
            * Push API
            * Service worker API
            * See all…
          Web API guides
            * Using the Web animation API
            * Using the Fetch API
            * Working with the History API
            * Using the Web speech API
            * Using web workers
      All

        All web technology

          Technologies
            * Accessibility
            * HTTP
            * URI
            * Web extensions
            * WebAssembly
            * WebDriver
            * See all…
          Topics
            * Media
            * Performance
            * Privacy
            * Security
            * Progressive web apps
      Learn

        Learn web development

          Frontend developer course
            * Getting started modules
            * Core modules
            * MDN Curriculum
            * Check out the video course from Scrimba, our partner
          Learn HTML
            * Structuring content with HTML module
          Learn CSS
            * CSS styling basics module
            * CSS layout module
          Learn JavaScript
            * Dynamic scripting with JavaScript module
      Tools

        Discover our tools

            * MCP server
            * Playground
            * HTTP Observatory
            * Border-image generator
            * Border-radius generator
            * Box-shadow generator
            * Color format converter
            * Color mixer
            * Shape generator
      About

        Get to know MDN better

            * About MDN
            * Advertise with us
            * Community
            * MDN on GitHub
      Blog
  Toggle sidebar
   1. Web
   2. HTTP
   3. Reference
   4. Headers
   5. Cache-Control
    Theme
        * OS default
        * Light
        * Dark
    English (US)
        Remember language Learn more
        * Deutsch
        * English (US)
        * Español
        * Français
        * 日本語
        * 한국어
        * Português (do Brasil)
        * Русский
        * 中文 (简体)
        * 正體中文 (繁體)

      Cache-Control header

        Baseline
        Widely available

        This feature is well established and works across many devices and browser versions. It’s been available across browsers since July 2015.

          * See full compatibility
          * Learn more

      The HTTP Cache-Control header holds directives (instructions) in both requests and responses that control caching in browsers and shared caches (e.g., Proxies, CDNs).

      Header type                      Request header, Response header
      Forbidden request header         No                             
      CORS-safelisted response header  Yes                            
      

    In this article

      * Syntax
      * Vocabulary
      * Directives
      * Use Cases
      * Specifications
      * Browser compatibility
      * See also

      Syntax

          http
        Cache-Control: <directive>, <directive>, ...

      Cache directives follow these rules:

        * Caching directives are case-insensitive. However, lowercase is recommended because some implementations do not recognize uppercase directives.
        * Multiple directives are permitted and must be comma-separated (e.g., Cache-control: max-age=180, public).
        * Some directives have an optional argument. When an argument is provided, it is separated from the directive name by an equals symbol (=). Typically, arguments for the directives are integers and are therefore not enclosed in quote characters (e.g., Cache-control: max-age=12).

      Cache directives

      The following table lists the standard Cache-Control directives:

      Request         Response              
      max-age         max-age               
      max-stale       -                     
      min-fresh       -                     
      -               s-maxage              
      no-cache        no-cache              
      no-store        no-store              
      no-transform    no-transform          
      only-if-cached  -                     
      -               must-revalidate       
      -               proxy-revalidate      
      -               must-understand       
      -               private               
      -               public                
      -               immutable             
      -               stale-while-revalidate
      stale-if-error  stale-if-error        
      

      Note: Check the compatibility table for their support; user agents that don't recognize them should ignore them.

      Vocabulary

      This section defines the terms used in this document, some of which are from the specification.

      (HTTP) cache

      Implementation that holds requests and responses for reusing in subsequent requests. It can be either a shared cache or a private cache.

      Shared cache

      Cache that exists between the origin server and clients (e.g., Proxy, CDN). It stores a single response and reuses it with multiple users — so developers should avoid storing personalized contents to be cached in the shared cache.

      Private cache

      Cache that exists in the client. It is also called local cache or browser cache. It can store and reuse personalized content for a single user.

      Store response

      Store a response in caches when the response is cacheable. However, the cached response is not always reused as-is. (Usually, "cache" means storing a response.)

      Reuse response

      Reuse cached responses for subsequent requests.

      Revalidate response

      Ask the origin server whether or not the stored response is still fresh. Usually, the revalidation is done through a conditional request.

      Fresh response

      Indicates that the response is fresh. This usually means the response can be reused for subsequent requests, depending on request directives.

      Stale response

      Indicates that the response is a stale response. This usually means the response can't be reused as-is. Cache storage isn't required to remove stale responses immediately because revalidation could change the response from being stale to being fresh again.

      Age

      The time since a response was generated. It is a criterion for whether a response is fresh or stale.

      Directives

      This section lists directives that affect caching — both response directives and request directives.

      Response Directives

      max-age

      The max-age=N response directive indicates that the response remains fresh until N seconds after the response is generated.

          http
        Cache-Control: max-age=604800

      Indicates that caches can store this response and reuse it for subsequent requests while it's fresh.

      Note that max-age is not the elapsed time since the response was received; it is the elapsed time since the response was generated on the origin server. So if the other cache(s) — on the network route taken by the response — store the response for 100 seconds (indicated using the Age response header field), the browser cache would deduct 100 seconds from its freshness lifetime.

      If the max-age value is negative (for example, -1) or isn't an integer (for example, 3599.99), then the caching behavior is unspecified. Caches are encouraged to treat the value as if it were 0 (this is noted in the Calculating Freshness Lifetime section of the HTTP specification).

          http
        Cache-Control: max-age=604800 Age: 100

      s-maxage

      The s-maxage response directive indicates how long the response remains fresh in a shared cache. The s-maxage directive is ignored by private caches, and overrides the value specified by the max-age directive or the Expires header for shared caches, if they are present.

          http
        Cache-Control: s-maxage=604800

      no-cache

      The no-cache response directive indicates that the response can be stored in caches, but the response must be validated with the origin server before each reuse, even when the cache is disconnected from the origin server.

          http
        Cache-Control: no-cache

      If you want caches to always check for content updates while reusing stored content, no-cache is the directive to use. It does this by requiring caches to revalidate each request with the origin server.

      Note that no-cache does not mean "don't cache". no-cache allows caches to store a response but requires them to revalidate it before reuse. If the sense of "don't cache" that you want is actually "don't store", then no-store is the directive to use.

        Note: The no-cache directive does not guarantee revalidation for history navigations — such as those made using the Back button. If the back/forward cache (bfcache) is used, the browser restores a snapshot of the page without revalidating. Even when bfcache is not used, the browser may still serve the cached response without revalidating. This is allowed by the specification because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

      must-revalidate

      The must-revalidate response directive indicates that the response can be stored in caches and can be reused while fresh. If the response becomes stale, it must be validated with the origin server before reuse.

      Typically, must-revalidate is used with max-age.

          http
        Cache-Control: max-age=604800, must-revalidate

      HTTP allows caches to reuse stale responses when they are disconnected from the origin server. must-revalidate is a way to prevent this from happening - either the stored response is revalidated with the origin server or a 504 (Gateway Timeout) response is generated.

        Note: The must-revalidate directive does not guarantee revalidation for history navigations — such as those made using the Back button. If the back/forward cache (bfcache) is used, the browser restores a snapshot of the page without revalidating. Even when bfcache is not used, the browser may still serve the cached response without revalidating. This is allowed by the specification because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

      proxy-revalidate

      The proxy-revalidate response directive is the equivalent of must-revalidate, but specifically for shared caches only.

      no-store

      The no-store response directive indicates that any caches of any kind (private or shared) should not store this response.

          http
        Cache-Control: no-store

      private

      The private response directive indicates that the response can be stored only in a private cache (e.g., local caches in browsers).

          http
        Cache-Control: private

      You should add the private directive for user-personalized content, especially for responses received after login and for sessions managed via cookies.

      If you forget to add private to a response with personalized content, then that response can be stored in a shared cache and end up being reused for multiple users, which can cause personal information to leak.

      You should also set private on responses that include a Content Security Policy (CSP) nonce. Because shared caches do not automatically avoid caching responses with nonces, omitting private can cause the same nonce to be served to multiple users, weakening XSS protection.

      public

      The public response directive indicates that the response can be stored in a shared cache. Responses for requests with Authorization header fields must not be stored in a shared cache; however, the public directive will cause such responses to be stored in a shared cache.

          http
        Cache-Control: public

      In general, when pages are under Basic Auth or Digest Auth, the browser sends requests with the Authorization header. This means that the response is access-controlled for restricted users (who have accounts), and it's fundamentally not shared-cacheable, even if it has max-age.

      You can use the public directive to unlock that restriction.

          http
        Cache-Control: public, max-age=604800

      Note that s-maxage or must-revalidate also unlock that restriction.

      If a request doesn't have an Authorization header, or you are already using s-maxage or must-revalidate in the response, then you don't need to use public.

      must-understand

      The must-understand response directive indicates that a cache should store the response only if it understands the requirements for caching based on status code.

      must-understand should be coupled with no-store for fallback behavior.

          http
        Cache-Control: must-understand, no-store

      If a cache doesn't support must-understand, it will be ignored. If no-store is also present, the response isn't stored.

      If a cache supports must-understand, it stores the response with an understanding of cache requirements based on its status code.

      no-transform

      Some intermediaries transform content for various reasons. For example, some convert images to reduce transfer size. In some cases, this is undesirable for the content provider.

      no-transform indicates that any intermediary (regardless of whether it implements a cache) shouldn't transform the response contents.

      immutable

      The immutable response directive indicates that the response will not be updated while it's fresh.

          http
        Cache-Control: public, max-age=604800, immutable

      A modern best practice for static resources is to include version/hashes in their URLs, while never modifying the resources — but instead, when necessary, updating the resources with newer versions that have new version-numbers/hashes, so that their URLs are different. That's called the cache-busting pattern.

          html
        <script src="https://example.com/react.0.0.0.js"></script>

      When a user reloads the browser, the browser will send conditional requests for validating to the origin server. But it's not necessary to revalidate those kinds of static resources even when a user reloads the browser, because they're never modified. immutable tells a cache that the response is immutable while it's fresh and avoids those kinds of unnecessary conditional requests to the server.

      When you use a cache-busting pattern for resources and apply them to a long max-age, you can also add immutable to avoid revalidation.

      stale-while-revalidate

      The stale-while-revalidate response directive indicates that the cache could reuse a stale response while it revalidates it to a cache.

          http
        Cache-Control: max-age=604800, stale-while-revalidate=86400

      In the example above, the response is fresh for 7 days (604800s). After 7 days it becomes stale, but the cache is allowed to reuse it for any requests that are made in the following day (86400s), provided that they revalidate the response in the background.

      Revalidation will make the cache be fresh again, so it appears to clients that it was always fresh during that period — effectively hiding the latency penalty of revalidation from them.

      If no request happened during that period, the cache became stale and the next request will revalidate normally.

      stale-if-error

      The stale-if-error response directive indicates that the cache can reuse a stale response when an upstream server generates an error, or when the error is generated locally. Here, an error is considered any response with a status code of 500, 502, 503, or 504.

          http
        Cache-Control: max-age=604800, stale-if-error=86400

      In the example above, the response is fresh for 7 days (604800s). Afterwards, it becomes stale, but can be used for an extra 1 day (86400s) when an error is encountered.

      After the stale-if-error period passes, the client will receive any error generated.

      Request Directives

      no-cache

      The no-cache request directive asks caches to validate the response with the origin server before reuse.

          http
        Cache-Control: no-cache

      no-cache allows clients to request the most up-to-date response even if the cache has a fresh response.

      Browsers usually add no-cache to requests when users are force reloading a page.

      no-store

      The no-store request directive allows a client to request that caches refrain from storing the request and corresponding response — even if the origin server's response could be stored.

          http
        Cache-Control: no-store

      max-age

      The max-age=N request directive indicates that the client allows a stored response that is generated on the origin server within N seconds — where N may be any non-negative integer (including 0).

          http
        Cache-Control: max-age=10800

      In the case above, if the response with Cache-Control: max-age=10800 was generated more than 3 hours ago (calculated from max-age and the Age header), the cache couldn't reuse that response.

      Many browsers use this directive for reloading, as explained below.

          http
        Cache-Control: max-age=0

      max-age=0 is a workaround for no-cache, because many old (HTTP/1.0) cache implementations don't support no-cache. Recently browsers are still using max-age=0 in "reloading" — for backward compatibility — and alternatively using no-cache to cause a "force reloading".

      If the max-age value is negative (for example, -1) or isn't an integer (for example, 3599.99), then the caching behavior is unspecified. Caches are encouraged to treat the value as if it were 0.

        Note: The max-age directive does not guarantee revalidation for history navigations — such as those made using the Back button. If the back/forward cache (bfcache) is used, the browser restores a snapshot of the page without revalidating. Even when bfcache is not used, the browser may still serve the cached response without revalidating. This is allowed by the specification because history navigations are usually treated as restoring a snapshot of a historical session and not a new request for a previously visited page.

      max-stale

      The max-stale=N request directive indicates that the client allows a stored response that is stale within N seconds. If no N value is specified, the client will accept a stale response of any age.

          http
        Cache-Control: max-stale=3600

      For example, a request with the header above indicates that the browser will accept a stale response from the cache that has expired within the last hour.

      Clients can use this header when the origin server is down or too slow and can accept cached responses from caches even if they are a bit old.

      Note that the major browsers do not support requests with max-stale.

      min-fresh

      The min-fresh=N request directive indicates that the client allows a stored response that is fresh for at least N seconds.

          http
        Cache-Control: min-fresh=600

      In the case above, if the response with Cache-Control: max-age=3600 was stored in caches 51 minutes ago, the cache couldn't reuse that response.

      Clients can use this header when the user requires the response to not only be fresh, but also requires that it won't be updated for a period of time.

      Note that the major browsers do not support requests with min-fresh.

      no-transform

      Same meaning that no-transform has for a response, but for a request instead.

      only-if-cached

      The client indicates that an already-cached response should be returned. If a cache has a stored response, even a stale one, it will be returned. If no cached response is available, a 504 Gateway Timeout response will be returned.

      stale-if-error

      The stale-if-error request directive indicates that the browser is interested in receiving stale content on error from any intermediate server for a particular origin. This is not supported by any browser (see Browser compatibility).

      Use Cases

      Preventing storing

      If you don't want a response stored in caches, use the no-store directive.

          http
        Cache-Control: no-store

      Note that no-cache means "it can be stored but don't reuse before validating" — so it's not for preventing a response from being stored.

          http
        Cache-Control: no-cache

      In theory, if directives are conflicted, the most restrictive directive should be honored. So the example below is basically meaningless because private, no-cache, max-age=0 and must-revalidate conflict with no-store.

          http
        # conflicted Cache-Control: private, no-cache, no-store, max-age=0, must-revalidate # equivalent to Cache-Control: no-store

      Caching static assets with "cache busting"

      When you build static assets with versioning/hashing mechanisms, adding a version/hash to the filename or query string is a good way to manage caching.

      For example:

          html
        <!-- index.html --> <script src="/assets/react.min.js"></script> <img src="/assets/hero.png" width="900" height="400" />

      The React library version will change when you update the library, and hero.png will also change when you edit the picture. So those are hard to store in a cache with max-age.

      In such a case, you could address the caching needs by using a specific, numbered version of the library, and including the hash of the picture in its URL.

          html
        <!-- index.html --> <script src="/assets/react.0.0.0min.js"></script> <img src="/assets/hero.png?hash=deadbeef" width="900" height="400" />

      You can add a long max-age value and immutable because the content will never change.

          http
        # /assets/* Cache-Control: max-age=31536000, immutable

      When you update the library or edit the picture, new content should have a new URL, and caches aren't reused. That is called the "cache busting" pattern.

      Use a no-cache to make sure that the HTML response itself is not cached. no-cache could cause revalidation, and the client will correctly receive a new version of the HTML response and static assets.

          http
        # /index.html Cache-Control: no-cache

      Note: If index.html is controlled under Basic Authentication or Digest Authentication, files under /assets are not stored in the shared cache. If /assets/ files are suitable for storing in a shared cache, you also need one of public, s-maxage or must-revalidate.

      Up-to-date contents always

      For content that's generated dynamically, or that's static but updated often, you want a user to always receive the most up-to-date version.

      If you don't add a Cache-Control header because the response is not intended to be cached, that could cause an unexpected result. Cache storage is allowed to cache it heuristically — so if you have any requirements on caching, you should always indicate them explicitly, in the Cache-Control header.

      Adding no-cache to the response causes revalidation to the server, so you can serve a fresh response every time — or if the client already has a new one, just respond 304 Not Modified.

          http
        Cache-Control: no-cache

      Most HTTP/1.0 caches don't support no-cache directives, so historically max-age=0 was used as a workaround. But only max-age=0 could cause a stale response to be reused when caches disconnected from the origin server. must-revalidate addresses that. That's why the example below is equivalent to no-cache.

          http
        Cache-Control: max-age=0, must-revalidate

      But for now, you can simply use no-cache instead.

      Clearing an already-stored cache

      There are no cache directives for clearing already-stored responses from caches on intermediate servers.

      Imagine that clients/caches store a fresh response for a path, with no request flight to the server. There is nothing a server could do to that path.

      Clear-Site-Data: cache can be used to clear every stored response for a site in the browser cache, so use this with care. Note that this will not affect shared or intermediate caches.

      Specifications

      Specification                          
      HTTP Caching                           
      # field.cache-control                  
      HTTP Immutable Responses               
      # the-immutable-cache-control-extension
      

      Browser compatibility

      Enable JavaScript to view this browser compatibility table.

      See also

        * HTTP caching
        * Caching Tutorial for Web Authors and Webmasters
        * Caching best practices & max-age gotchas
        * Cache-Control for Civilians
        * RFC 9111 – HTTP Caching
        * RFC 5861 – HTTP Cache-Control Extensions for Stale Content
        * RFC 8246 – HTTP Immutable Responses

        Help improve MDN

        Was this page helpful to you?
          Yes No
        Learn how to contribute

        This page was last modified on Dec 12, 2026 by MDN contributors.

          View this page on GitHub • Report a problem with this content
      Filter sidebar Clear filter input
       1. HTTP
       2. Guides
       3. Overview of HTTP
       4. Evolution of HTTP
       5. A typical HTTP session
       6. HTTP messages
       7. Media types
           1. Common types
       8. Compression in HTTP
       9. HTTP caching
      10. HTTP authentication
      11. Using HTTP cookies
      12. Redirections in HTTP
      13. Conditional requests
      14. Range requests
      15. Client hints
      16. User-Agent reduction
      17. Compression Dictionary Transport
      18. Network Error Logging
      19. Content negotiation
           1. Default Accept values
      20. Browser detection using the UA string
      21. Connection management in HTTP/1.x
      22. Protocol upgrade mechanism
      23. Proxy servers and tunneling
           1. Proxy Auto-Configuration (PAC) file
      24. Security and privacy
           1. HTTP Observatory
           2. Practical implementation guides
           3. Permissions Policy
           4. IFrame credentialless
           5. Fetch metadata
           6. Cross-Origin Resource Sharing (CORS)
           7. CORS errors
               1. Reason: CORS disabled
               2. Reason: CORS header 'Access-Control-Allow-Origin' does not match 'xyz'
               3. Reason: CORS header 'Access-Control-Allow-Origin' missing
               4. Reason: CORS header 'Origin' cannot be added
               5. Reason: CORS preflight channel did not succeed
               6. Reason: CORS request did not succeed
               7. Reason: CORS request external redirect not allowed
               8. Reason: CORS request not HTTP
               9. Reason: Credential is not supported if the CORS header 'Access-Control-Allow-Origin' is '*'
              10. Reason: Did not find method in CORS header 'Access-Control-Allow-Methods'
              11. Reason: expected 'true' in CORS header 'Access-Control-Allow-Credentials'
              12. Reason: invalid token 'xyz' in CORS header 'Access-Control-Allow-Headers'
              13. Reason: invalid token 'xyz' in CORS header 'Access-Control-Allow-Methods'
              14. Reason: missing token 'xyz' in CORS header 'Access-Control-Allow-Headers' from CORS preflight channel
              15. Reason: Multiple CORS header 'Access-Control-Allow-Origin' not allowed
           8. Content Security Policy (CSP)
               1. Errors and warnings
      25. Reference
      26. HTTP headers
           1. Accept
           2. Accept-CH
           3. Accept-Encoding
           4. Accept-Language
           5. Accept-Patch
           6. Accept-Post
           7. Accept-Query
           8. Accept-Ranges
           9. Access-Control-Allow-Credentials
          10. Access-Control-Allow-Headers
          11. Access-Control-Allow-Methods
          12. Access-Control-Allow-Origin
          13. Access-Control-Expose-Headers
          14. Access-Control-Max-Age
          15. Access-Control-Request-Headers
          16. Access-Control-Request-Method
          17. Activate-Storage-Access
          18. Age
          19. Allow
          20. Alt-Svc
          21. Alt-Used
          22. Attribution-Reporting-Eligible
          23. Attribution-Reporting-Register-Source
          24. Attribution-Reporting-Register-Trigger
          25. Authorization
          26. Available-Dictionary
          27. Cache-Control
          28. Clear-Site-Data
          29. Connection
          30. Content-Digest
          31. Content-Disposition
          32. Content-DPR
          33. Content-Encoding
          34. Content-Language
          35. Content-Length
          36. Content-Location
          37. Content-Range
          38. Content-Security-Policy
          39. Content-Security-Policy-Report-Only
          40. Content-Type
          41. Cookie
          42. Critical-CH
          43. Cross-Origin-Embedder-Policy
          44. Cross-Origin-Embedder-Policy-Report-Only
          45. Cross-Origin-Opener-Policy
          46. Cross-Origin-Resource-Policy
          47. Date
          48. Device-Memory
          49. Dictionary-ID
          50. DNT
          51. Downlink
          52. DPR
          53. Early-Data
          54. ECT
          55. ETag
          56. Expect
          57. Expect-CT
          58. Expires
          59. Forwarded
          60. From
          61. Host
          62. Idempotency-Key
          63. If-Match
          64. If-Modified-Since
          65. If-None-Match
          66. If-Range
          67. If-Unmodified-Since
          68. Integrity-Policy
          69. Integrity-Policy-Report-Only
          70. Keep-Alive
          71. Last-Modified
          72. Link
          73. Location
          74. Max-Forwards
          75. NEL
          76. No-Vary-Search
          77. Observe-Browsing-Topics
          78. Origin
          79. Origin-Agent-Cluster
          80. Permissions-Policy
          81. Permissions-Policy-Report-Only
          82. Pragma
          83. Prefer
          84. Preference-Applied
          85. Priority
          86. Proxy-Authenticate
          87. Proxy-Authorization
          88. Range
          89. Referer
          90. Referrer-Policy
          91. Refresh
          92. Report-To
          93. Reporting-Endpoints
          94. Repr-Digest
          95. Retry-After
          96. RTT
          97. Save-Data
          98. Sec-Browsing-Topics
          99. Sec-CH-Device-Memory
         100. Sec-CH-DPR
         101. Sec-CH-Prefers-Color-Scheme
         102. Sec-CH-Prefers-Reduced-Motion
         103. Sec-CH-Prefers-Reduced-Transparency
         104. Sec-CH-UA
         105. Sec-CH-UA-Arch
         106. Sec-CH-UA-Bitness
         107. Sec-CH-UA-Form-Factors
         108. Sec-CH-UA-Full-Version
         109. Sec-CH-UA-Full-Version-List
         110. Sec-CH-UA-Mobile
         111. Sec-CH-UA-Model
         112. Sec-CH-UA-Platform
         113. Sec-CH-UA-Platform-Version
         114. Sec-CH-UA-WoW64
         115. Sec-CH-Viewport-Height
         116. Sec-CH-Viewport-Width
         117. Sec-CH-Width
         118. Sec-Fetch-Dest
         119. Sec-Fetch-Mode
         120. Sec-Fetch-Site
         121. Sec-Fetch-Storage-Access
         122. Sec-Fetch-User
         123. Sec-GPC
         124. Sec-Private-State-Token
         125. Sec-Private-State-Token-Crypto-Version
         126. Sec-Private-State-Token-Lifetime
         127. Sec-Purpose
         128. Sec-Redemption-Record
         129. Sec-Speculation-Tags
         130. Sec-WebSocket-Accept
         131. Sec-WebSocket-Extensions
         132. Sec-WebSocket-Key
         133. Sec-WebSocket-Protocol
         134. Sec-WebSocket-Version
         135. Server
         136. Server-Timing
         137. Service-Worker
         138. Service-Worker-Allowed
         139. Service-Worker-Navigation-Preload
         140. Set-Cookie
         141. Set-Login
         142. SourceMap
         143. Speculation-Rules
         144. Strict-Transport-Security
         145. Supports-Loading-Mode
         146. TE
         147. Timing-Allow-Origin
         148. Tk
         149. Trailer
         150. Transfer-Encoding
         151. Upgrade
         152. Upgrade-Insecure-Requests
         153. Use-As-Dictionary
         154. User-Agent
         155. Vary
         156. Via
         157. Viewport-Width
         158. Want-Content-Digest
         159. Want-Repr-Digest
         160. Warning
         161. Width
         162. WWW-Authenticate
         163. X-Content-Type-Options
         164. X-DNS-Prefetch-Control
         165. X-Forwarded-For
         166. X-Forwarded-Host
         167. X-Forwarded-Proto
         168. X-Frame-Options
         169. X-Permitted-Cross-Domain-Policies
         170. X-Powered-By
         171. X-Robots-Tag
         172. X-XSS-Protection
      27. HTTP request methods
           1. CONNECT
           2. DELETE
           3. GET
           4. HEAD
           5. OPTIONS
           6. PATCH
           7. POST
           8. PUT
           9. QUERY
          10. TRACE
      28. HTTP response status codes
           1. 100 Continue
           2. 101 Switching Protocols
           3. 103 Early Hints
           4. 200 OK
           5. 201 Created
           6. 202 Accepted
           7. 203 Non-Authoritative Information
           8. 204 No Content
           9. 205 Reset Content
          10. 206 Partial Content
          11. 207 Multi-Status
          12. 208 Already Reported
          13. 226 IM Used
          14. 300 Multiple Choices
          15. 301 Moved Permanently
          16. 302 Found
          17. 303 See Other
          18. 304 Not Modified
          19. 307 Temporary Redirect
          20. 308 Permanent Redirect
          21. 400 Bad Request
          22. 401 Unauthorized
          23. 402 Payment Required
          24. 403 Forbidden
          25. 404 Not Found
          26. 405 Method Not Allowed
          27. 406 Not Acceptable
          28. 407 Proxy Authentication Required
          29. 408 Request Timeout
          30. 409 Conflict
          31. 410 Gone
          32. 411 Length Required
          33. 412 Precondition Failed
          34. 413 Content Too Large
          35. 414 URI Too Long
          36. 415 Unsupported Media Type
          37. 416 Range Not Satisfiable
          38. 417 Expectation Failed
          39. 418 I'm a teapot
          40. 421 Misdirected Request
          41. 422 Unprocessable Content
          42. 423 Locked
          43. 424 Failed Dependency
          44. 425 Too Early
          45. 426 Upgrade Required
          46. 428 Precondition Required
          47. 429 Too Many Requests
          48. 431 Request Header Fields Too Large
          49. 451 Unavailable For Legal Reasons
          50. 500 Internal Server Error
          51. 501 Not Implemented
          52. 502 Bad Gateway
          53. 503 Service Unavailable
          54. 504 Gateway Timeout
          55. 505 HTTP Version Not Supported
          56. 506 Variant Also Negotiates
          57. 507 Insufficient Storage
          58. 508 Loop Detected
          59. 510 Not Extended
          60. 511 Network Authentication Required
      29. CSP directives
           1. base-uri
           2. block-all-mixed-content
           3. child-src
           4. connect-src
           5. default-src
           6. fenced-frame-src
           7. font-src
           8. form-action
           9. frame-ancestors
          10. frame-src
          11. img-src
          12. manifest-src
          13. media-src
          14. object-src
          15. prefetch-src
          16. report-to
          17. report-uri
          18. require-trusted-types-for
          19. sandbox
          20. script-src
          21. script-src-attr
          22. script-src-elem
          23. style-src
          24. style-src-attr
          25. style-src-elem
          26. trusted-types
          27. upgrade-insecure-requests
          28. worker-src
      30. Permissions-Policy directives
           1. accelerometer
           2. ambient-light-sensor
           3. aria-notify
           4. attribution-reporting
           5. autoplay
           6. bluetooth
           7. browsing-topics
           8. camera
           9. captured-surface-control
          10. ch-ua-high-entropy-values
          11. clipboard-read
          12. clipboard-write
          13. compute-pressure
          14. cross-origin-isolated
          15. deferred-fetch
          16. deferred-fetch-minimal
          17. display-capture
          18. encrypted-media
          19. fullscreen
          20. gamepad
          21. geolocation
          22. gyroscope
          23. hid
          24. identity-credentials-get
          25. idle-detection
          26. language-detector
          27. language-model
          28. local-fonts
          29. local-network
          30. local-network-access
          31. loopback-network
          32. magnetometer
          33. microphone
          34. midi
          35. on-device-speech-recognition
          36. otp-credentials
          37. payment
          38. picture-in-picture
          39. private-state-token-issuance
          40. private-state-token-redemption
          41. publickey-credentials-create
          42. publickey-credentials-get
          43. screen-wake-lock
          44. serial
          45. speaker-selection
          46. storage-access
          47. summarizer
          48. translator
          49. unload
          50. usb
          51. web-app-installation
          52. web-share
          53. window-management
          54. xr-spatial-tracking
      31. HTTP resources and specifications

      Your blueprint for a better internet.

      * 
      * 
      * 
      * 
      * 
    MDN
      * About
      * Blog
      * Mozilla careers
      * Advertise with us
      * MDN Plus
      * Product help
    Contribute
      * MDN Community
      * Community resources
      * Writing guidelines
      * MDN Discord
      * MDN on GitHub
    Developers
      * Web technologies
      * Learn web development
      * Guides
      * Tutorials
      * Glossary
      * Hacks blog
      * Website Privacy Notice
      * Telemetry Settings
      * Legal
      * Community Participation Guidelines

    Portions of this content are ©1998–2026 by individual mozilla.org contributors. Content available under a Creative Commons license.
