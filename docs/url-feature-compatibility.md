# PhiUSIIL Feature Compatibility & Zero-Fetch Policy Matrix

## Architectural Context
The Phishing Detection System operates under a mandatory **Zero-Fetch URL Policy**:
- The application processes the submitted URL string locally in memory.
- The application strictly **NEVER** issues HTTP/HTTPS requests to the target URL, never executes remote JavaScript, never fetches webpage HTML, and never performs runtime DNS lookups.
- This architectural constraint guarantees immunity against Server-Side Request Forgery (SSRF), credential leakage, target IP reconnaissance, and drive-by malware infections.

The **PhiUSIIL Phishing URL Dataset** (UCI Machine Learning Repository ID: 967) contains 54 features extracted from both the raw URL structure and the target webpage's underlying HTML/DOM structure.

Below is the comprehensive analysis and feature compatibility classification for all 54 features.

---

## Compatibility Summary
- **Total Features Analyzed**: 54
- **Category A (URL_ONLY / Production Compatible)**: 25 features (46.3%)
- **Category B (Webpage / DNS Dependent / Production Incompatible)**: 29 features (53.7%)

---

## Complete Feature Compatibility Table

| # | Feature Name | Description | Available from raw URL? | Requires Webpage? | Requires DNS? | Requires External Request? | Production Compatible? | Architectural Reason / Justification |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `URLLength` | Total character count of the full URL | **Yes** | No | No | No | **YES** | Deterministic string length calculation. |
| 2 | `DomainLength` | Character count of the domain name | **Yes** | No | No | No | **YES** | Deterministic string length of netloc. |
| 3 | `IsDomainIP` | Binary flag if host is an IPv4 or IPv6 address | **Yes** | No | No | No | **YES** | Lexical regex / IP parse validation. |
| 4 | `TLDLength` | Character length of the Top-Level Domain | **Yes** | No | No | No | **YES** | Pure lexical string extraction. |
| 5 | `NoOfSubDomain` | Number of subdomains in domain hierarchy | **Yes** | No | No | No | **YES** | Lexical dot count in domain name. |
| 6 | `NoOfLettersInURL` | Total count of alphabetic characters `[a-zA-Z]` | **Yes** | No | No | No | **YES** | Lexical character counting. |
| 7 | `NoOfDegitsInURL` | Total count of numerical digits `[0-9]` | **Yes** | No | No | No | **YES** | Lexical digit counting. |
| 8 | `NoOfEqualsInURL` | Count of `=` characters (query parameters) | **Yes** | No | No | No | **YES** | Lexical character counting. |
| 9 | `NoOfQMarkInURL` | Count of `?` characters | **Yes** | No | No | No | **YES** | Lexical character counting. |
| 10 | `NoOfAmpersandInURL` | Count of `&` characters | **Yes** | No | No | No | **YES** | Lexical character counting. |
| 11 | `NoOfOtherSpecialCharsInURL` | Count of special characters (e.g. `@`, `-`, `_`, `%`) | **Yes** | No | No | No | **YES** | Lexical character counting. |
| 12 | `SpcharRatioInURL` | Ratio of special characters to total URL length | **Yes** | No | No | No | **YES** | Lexical arithmetic computation. |
| 13 | `IsHTTPS` | Binary indicator for `https://` protocol scheme | **Yes** | No | No | No | **YES** | Lexical scheme inspection. |
| 14 | `CharContinuationRate` | Rate of consecutive identical character repetitions | **Yes** | No | No | No | **YES** | Lexical string statistical metric. |
| 15 | `TLDLegitimateProb` | Statistical legitimacy prior probability of TLD | **Yes** | No | No | No | **YES** | Static lookup table against reference TLD stats. |
| 16 | `URLCharProb` | Observed character n-gram distribution probability | **Yes** | No | No | No | **YES** | Static language model evaluation of URL string. |
| 17 | `URLSimilarityIndex` | Lexical similarity score against known brand names | **Yes** | No | No | No | **YES** | Offline string edit-distance / similarity computation. |
| 18 | `NoOfObfuscatedChar` | Count of hex / URL-encoded escape characters (`%20`) | **Yes** | No | No | No | **YES** | Lexical regex detection of percent-encoding. |
| 19 | `ObfuscationRatio` | Ratio of obfuscated characters to URL length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 20 | `LetterRatioInURL` | Ratio of alphabetic characters to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 21 | `DegitRatioInURL` | Ratio of numeric digits to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 22 | `EqualsRatioInURL` | Ratio of `=` signs to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 23 | `QmarkRatioInURL` | Ratio of `?` signs to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 24 | `AmpersandRatioInURL` | Ratio of `&` signs to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 25 | `OtherSpcharRatioInURL` | Ratio of other special characters to total length | **Yes** | No | No | No | **YES** | Pure lexical computation. |
| 26 | `HasTitle` | Binary flag for presence of HTML `<title>` tag | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires fetching webpage HTML. |
| 27 | `Title` | Text content of HTML `<title>` tag | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM inspection. |
| 28 | `DomainTitleMatchScore` | Similarity between domain name and HTML title | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: title is unavailable without HTTP fetch. |
| 29 | `URLTitleMatchScore` | Similarity between URL string and HTML title | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: title is unavailable without HTTP fetch. |
| 30 | `HasFavicon` | Presence of `<link rel="icon">` or favicon file | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires network asset fetch. |
| 31 | `Robots` | Presence/content of `robots.txt` configuration | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires separate HTTP GET request. |
| 32 | `IsResponsive` | CSS media queries / responsive viewport meta tag | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM / CSS inspection. |
| 33 | `NoOfURLRedirect` | Number of HTTP redirects (301, 302, JS redirects) | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires following HTTP redirect hops. |
| 34 | `NoOfSelfRedirect` | Redirects pointing back to the same origin | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires network interaction. |
| 35 | `HasDescription` | Presence of `<meta name="description">` tag | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML parsing. |
| 36 | `NoOfPopup` | Presence of JavaScript `alert()`, `confirm()`, modals | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires client script parsing. |
| 37 | `NoOfiFrame` | Count of `<iframe>` elements in DOM | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM traversal. |
| 38 | `HasExternalFormSubmit` | Form `action` URL pointing to an external domain | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM form inspection. |
| 39 | `HasSocialNet` | Presence of outbound links to Facebook, Twitter, etc. | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML body link parsing. |
| 40 | `HasSubmitButton` | Presence of `<input type="submit">` or `<button>` | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 41 | `HasHiddenFields` | Count of `<input type="hidden">` tags | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 42 | `HasPasswordField` | Presence of `<input type="password">` tag | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 43 | `Bank` | Keyword match for banking entities in webpage text | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires webpage body content. |
| 44 | `Pay` | Keyword match for payment terms in webpage text | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires webpage body content. |
| 45 | `Crypto` | Keyword match for cryptocurrency terms in text | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires webpage body content. |
| 46 | `NoOfImage` | Total count of `<img>` tags on page | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 47 | `NoOfCSS` | Total count of external/inline CSS stylesheets | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 48 | `NoOfJS` | Total count of `<script>` tags on page | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 49 | `NoOfSelfRef` | Count of internal hyperlinks referencing same domain | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 50 | `NoOfEmptyRef` | Count of `<a href="#">` or empty hyperlinks | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 51 | `NoOfExternalRef` | Count of outbound external hyperlinks | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires HTML DOM parsing. |
| 52 | `LineOfCode` | Total lines of code in HTML source | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires downloading page source. |
| 53 | `LargestLineLength` | Maximum character length of any HTML line | No | **Yes** | No | **Yes** | **NO** | Violates Zero-Fetch: requires downloading page source. |
| 54 | `DomainRegistrationLength` | WHOIS domain age / expiry duration | No | No | **Yes** | **Yes** | **NO** | Violates Zero-Fetch: requires external WHOIS/DNS queries. |

---

## Production Pipeline Strategy
1. **Zero-Fetch Compliance**: In Phase 2 model development, the Link Classifier will be trained **strictly using the 25 Category A (URL_ONLY) features** (plus engineered Shannon entropy and domain token metrics).
2. **Offline Research Benchmark**: The complete 54-feature set from PhiUSIIL can serve as an academic reference baseline to document the theoretical accuracy trade-off between full-content crawling (unsafe) versus pure-lexical inference (safe, instantaneous, SSRF-immune).
