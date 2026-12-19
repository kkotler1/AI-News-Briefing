# Build vs. Buy Economics in the Age of AI Coding Tools (as of Dec 2026)

Research notes for the "Build vs Buy" video. Scope: frameworks, SaaS disruption, vibe-coding outcomes, tool costs, hidden costs and code quality, security, and personal software.
Method note: 15 web searches/fetches. arxiv.org could not be fetched directly from this session (network block), so the arXiv paper figures come from search snippets of the arXiv abstract/PDF pages. Many figures below come from secondary coverage; this is flagged where it applies. "MEASURED" = data from a study or dataset; "OPINION" = commentary or forecast.

## 1. Classic build-vs-buy frameworks and the maintenance-cost figure

### Takeaway
The classic frameworks all say the same thing: build only what sets you apart, buy commodity functions, and count the cost of owning software, not just of writing it. The often-quoted "maintenance is 60-80% (or 50-80%) of lifetime cost" has no single clean primary source. It is a decades-old industry rule of thumb traced loosely to Boehm (1976) and Lientz and Swanson (1980-81) and repeated by Robert Glass.

### Cited Findings
- Maintenance figure, as commonly stated: "industry data indicate that between 60 and 80 percent of all effort expended on software will be expended after it is delivered." No specific study is named. — [Offutt, GMU course essay](https://cs.gmu.edu/~offutt/classes/437/maintessays/maintEvolutionOverview.html)
- The IEEE Technology Navigator says "studies consistently find that maintenance consumes 60 to 80 percent of total software costs over a system's operational life," again with no named primary study. — [IEEE TechNav](https://technav.ieee.org/topic/software-maintenance/)
- Lientz and Swanson (1980 book, survey of 487 data-processing organizations) found more than 50% of staff time went to maintenance. In their pilot of 69 organizations, about 60% of maintenance effort went to *enhancements* (new features), not bug fixes. Note that this is a share of maintenance effort, not of lifecycle cost. — [DZone on Lientz & Swanson](https://dzone.com/articles/lientz-and-swanson-software); [Unican course slides](https://ocw.unican.es/pluginfile.php/2171/course/section/2000/SMCOSTS.pdf)
- Boehm (1976) predicted maintenance would exceed 60% of total cost. This is the earliest attribution found. — [Unican slides](https://ocw.unican.es/pluginfile.php/2171/course/section/2000/SMCOSTS.pdf)
- A variant puts maintenance at "40 to 60 percent" of cost. — [SlideShare, Estimating Software Maintenance Costs](https://www.slideshare.net/slideshow/estimating-software-maintenance-costs/107832382)
- Frameworks, NOT re-fetched this session (stated from well-established sources; the writer should verify the links):
  - Martin Fowler, "Utility vs Strategic Dichotomy": utility software should be bought or done cheaply, while strategic software, where you differentiate, deserves in-house investment. — [martinfowler.com bliki](https://martinfowler.com/bliki/UtilityVsStrategicDichotomy.html)
  - Geoffrey Moore, "core vs context": invest scarce resources in "core" activities that differentiate you, and outsource or standardize "context."
  - Simon Wardley, Wardley mapping: components evolve from genesis to custom-built to product to commodity. Build at the genesis/custom stage and buy or rent commodities. — [Wardley, "Wardley Maps" (Medium)](https://medium.com/wardleymaps)
  - Gartner "Pace-Layered Application Strategy": systems of record (buy, change slowly), systems of differentiation, and systems of innovation (build or experiment fast).

### Inferences
- For the video, the honest framing is "most of software's cost has historically come after it ships." Present it as a widely cited rule of thumb (60-80%), not a precise measured fact.
- Lientz and Swanson's finding that most "maintenance" is actually enhancement fits the personal-software case well. When you own the tool, most of the ongoing work is adding the next thing you want, not fixing breakage.
- AI cuts the cost of the build phase much more than it cuts the cost of ownership (support, security, hosting, edge cases). So the frameworks still apply, but the build/buy break-even point has moved toward "build" for niche, single-user, non-critical tools.

### Gaps
- I could not access Robert Glass's "Frequently Forgotten Fundamental Facts" (IEEE Software, 2001) to confirm which primary source it cites for 60-80%.
- The Fowler, Moore, Wardley and Gartner definitions are stated from established knowledge and were not fetched in this session.

## 2. The "SaaSpocalypse" / AI disruption of SaaS, 2024-2026

### Takeaway
A sharp software-stock sell-off happened in early 2026 (named the "SaaSpocalypse" by Jefferies traders). It is widely tied to agentic AI launches, especially Anthropic's Claude Cowork. The most consistently reported figures are about $285B wiped out on Feb 3, 2026 and a software index down more than 20% year to date by early February. The counter-evidence: the famous "Klarna replaced Salesforce/Workday with AI" story was walked back, and Nadella's "collapse" remark was about restructuring apps, not ending them.

### Cited Findings
- MEASURED: S&P Global Market Intelligence's North American Technology Software Index was down more than 20% for the year through Feb 6, 2026. The iShares software ETF (IGV) was down about 21-23% at various points. — [Forbes, Peter Cohan, Feb 6, 2026](https://www.forbes.com/sites/petercohan/2026/02/06/saaspocalypse-now-ai-is-disrupting-saas---but-not-all-software-is-doomed/); [Long Angle](https://www.longangle.com/alts-education/software-ai)
- About $285B in software market capitalization was erased on Feb 3, 2026. Coverage ties this to the launch of Anthropic's Claude Cowork, and the term "SaaSpocalypse" is attributed to Jefferies traders. These are secondary sources. — [Taskade explainer](https://www.taskade.com/blog/saaspocalypse-explained); [Digital Applied](https://www.digitalapplied.com/blog/saaspocalypse-ai-agents-software-industry-analysis)
- Totals of "$1 trillion" and "$2 trillion" lost circulate. One source notes an earlier $2T figure was corrected as unsupported, so treat the trillion-dollar figures as estimates. — [Bull Oak](https://bulloak.com/blog/the-2026-saaspocalypse-what-the-ai-software-selloff-means-for-your-portfolio/); [FinancialContent, Mar 24, 2026](https://markets.financialcontent.com/stocks/article/marketminute-2026-3-24-the-2026-saaspocalypse-why-b2b-software-stocks-are-plunging-20)
- Unevenness: per-seat application vendors (Salesforce, Workday) were hit hardest, while infrastructure and security names (CrowdStrike, Palo Alto, Datadog) fell only about 5-10%. Broad market declines in March 2026 (the US/Israel-Iran conflict) muddy the year-to-date numbers. — [Digital Applied](https://www.digitalapplied.com/blog/saaspocalypse-ai-agents-software-industry-analysis); [Long Angle](https://www.longangle.com/alts-education/software-ai)
- OPINION (Forrester): "SaaS as we know it is dead." — [Forrester blog](https://www.forrester.com/blogs/saas-as-we-know-it-is-dead-how-to-survive-the-saas-pocalypse/)
- OPINION (Nadella, Dec 2024, BG2 podcast with Gurley and Gerstner): business applications are essentially "CRUD databases with business logic," and that logic will move to agents. The quote: "the notion that business applications exist, that's probably where they'll all collapse, right in the agent era." "SaaS is dead" is IDC's paraphrase, not a verbatim quote. — [Windows Central](https://www.windowscentral.com/microsoft/hey-why-do-i-need-excel-microsoft-ceo-satya-nadella-foresees-a-disruptive-agentic-ai-era-that-could-aggressively-collapse-saas-apps); [IDC, Dec 2, 2025](https://idc.com/resource-center/blog/is-saas-dead-rethinking-the-future-of-software-in-the-age-of-ai); [CX Today](https://www.cxtoday.com/crm/microsoft-ceo-ai-agents-will-transform-saas-as-we-know-it/)
- Klarna timeline (2024-25, older facts):
  - Aug 2024: CEO Sebastian Siemiatkowski says Klarna is shutting down Salesforce and Workday, with coverage implying in-house AI replacements. — [Inc.](https://www.inc.com/sam-blum/klarna-plans-to-shut-down-saas-providers-and-replace-them-with-ai.html)
  - Dec 2024: Klarna actually moved HR to Deel and stitched together other SaaS tools for CRM, and kept Slack (a Salesforce product). — [CX Today](https://www.cxtoday.com/crm/klarna-didnt-replace-salesforce-it-replaced-them-with-alternative-saas-apps/)
  - Mar 2025: Siemiatkowski said "We did not replace SaaS with an LLM, and storing CRM data in an LLM would have its limitations." They built an internal stack (Neo4j and other tools), he said he was "tremendously embarrassed," and he doubted that other companies would replace Salesforce with AI. — [Diginomica](https://www.diginomica.com/those-shutting-down-salesforce-and-workday-rumors-klarna-no-we-didnt-replace-saas-llm-admits-ceo); [TechCrunch, Mar 4, 2025](https://techcrunch.com/2025/03/04/klarna-ceo-doubts-that-other-companies-will-replace-salesforce-with-ai)
  - Klarna later rehired humans for customer service. — [Salesforce Ben](https://www.salesforceben.com/klarna-cut-ties-with-salesforce-to-go-all-in-on-ai-now-theyre-hiring-humans-back/)

### Inferences
- The market is repricing *seat-based, thin-workflow* SaaS, which is the same category a solo builder would try to sell. That supports point (a): a small CRUD-style SaaS has a weaker moat than ever.
- Klarna is the best cautionary tale for "build everything." Even a well-funded tech company ended up buying *different* SaaS rather than replacing it with AI. Systems of record (HR, payroll, CRM data) are still "buy."

### Gaps
- No primary market-data source (S&P, Bloomberg) was fetched for the $285B single-day figure. The figure comes from secondary explainers.
- I did not research whether software stocks recovered by Q4 2026. Check current IGV performance before stating "SaaS is down X%" on camera.

## 3. Vibe-coding outcomes: the app flood and revenue distribution

### Takeaway
App supply exploded in 2026: App Store submissions rose about 84% year on year in Q1, and the H1 total roughly matched all of 2025. Downloads grew only about 2%, so more apps are splitting the same demand. Revenue is extremely concentrated in older apps, and most new or AI products earn little or nothing. That is the data spine of "easy to build, hard to sell."

### Cited Findings
- MEASURED (Sensor Tower via The Information): 235,800 new App Store submissions in Q1 2026, up 84% from Q1 2025. Coverage credits vibe-coding tools (Claude Code, Codex). — [9to5Mac, Apr 6, 2026](https://9to5mac.com/2026/04/06/app-store-sees-84-surge-in-new-apps-as-ai-coding-tools-take-off/); [The Next Web](https://thenextweb.com/news/vibe-coding-apple-app-store-surge-crackdown)
- About 560,000 new apps in H1 2026, nearly as many as in all of 2025 (whose total is reported as about 557k-600k depending on the source), while downloads grew about 2%. — [Ground News aggregation](https://ground.news/article/app-store-added-nearly-as-many-new-apps-in-h1-2026-as-in-all-of-2025_2e10db); [kkm-mako](https://kkm-mako.com/en/blog/articles/app-store-review-delay-vibe-coding-crisis/)
- Projection (OPINION): 2026 could pass 1M submissions and beat the 2016 record of about 890k. — [TweakTown](https://www.tweaktown.com/news/112818/vibe-coding-is-flooding-the-app-store-with-new-apps-on-track-for-record-submissions-in-2026/index.html); [Bizstack](https://bizstack.tech/vibe-coding-is-pushing-app-store-submissions-toward-1-million-in-2026/)
- Apple blocked or removed some vibe-coding apps (Replit, Vibecode, Anything). Apple says it is "not targeting vibe coding apps specifically." — [The Next Web](https://thenextweb.com/news/vibe-coding-apple-app-store-surge-crackdown); [WinBuzzer](https://winbuzzer.com/2026/04/07/vibe-coding-app-store-surge-apple-crackdown-xcxwbn/)
- Source conflict: one outlet reports a 24% surge, against 84% in most others.
- MEASURED (RevenueCat State of Subscription Apps 2026; 115k+ apps, $16B+ revenue; figures via RevenueCat's summary and secondary coverage):
  - Apps launched before 2020 earn 69% of all subscription revenue, and apps launched in 2025 or later earn just 3%.
  - New subscription app launches reached more than 14,700 a month by Jan 2026.
  - 27.1% of subscription apps are "AI apps." Their median first-year revenue per payer is $30.16, against $21.37 for non-AI apps (+41%). But annual retention is 21.1% against 30.7%, refunds are 4.2% against 3.5%, and 59.8% of AI-app subscriptions are monthly, against 26.2%.
  - Sources: [RevenueCat report page](https://www.revenuecat.com/state-of-subscription-apps); [RevenueCat blog summary](https://www.revenuecat.com/blog/growth/subscription-app-trends-benchmarks-2026); [AppComps](https://appcomps.beehiiv.com/p/ai-apps-revenue-retention-2026); [SaaStr](https://saastr.com/the-top-10-learnings-from-revenuecats-state-of-subscription-apps-how-115000-mobile-apps-deliver-16b-in-revenue-whats-working-whats-quietly-killing-growth)
  - Third-party citation of RevenueCat data: only 17.3% of new apps reach $1k MRR within two years. — [founden.ai](https://founden.ai/articles/why-most-ai-built-apps-earn-0-and-how-to-get-paid-2026). This is secondary, so verify it in the report.
- MEASURED (Stripe 2025 annual letter): 20% of Stripe Atlas startups charged their first customer within 30 days in 2025, up from 8% in 2020. AI-native solo startups earned almost twice as much as other solo startups by year two, but at the 99th percentile AI and non-AI companies were much closer. — [Stripe newsroom](https://stripe.com/en-dk/newsroom/news/stripe-2025-update); [interactive explorer](https://vishalsachdev.github.io/stripe-annual-letter-2025/)
- Third-party, LOW CONFIDENCE (self-reported datasets): of 13,700+ Stripe-verified startups, 46.6% of AI products report any revenue, the median earner makes about $190/month, and 5.4% reach $10k/month. Another analysis finds 80.9% under $500 MRR among products that report revenue. — [BigIdeasDB](https://bigideasdb.com/do-vibe-coded-apps-make-money); [founden.ai](https://founden.ai/articles/why-most-ai-built-apps-earn-0-and-how-to-get-paid-2026)

### Inferences
- Supply nearly doubled while demand (downloads) stayed flat, so the average new app's share of attention roughly halved. This is the cleanest "easy to build, hard to sell" stat.
- The 69%/3% revenue split shows that incumbents' distribution and brand are the moat, not code.
- Stripe's data is a useful counterpoint: AI-native solo founders *who do sell* earn more, and they reach first revenue faster. Selling is still possible. It is a distribution game, not a building game.

### Gaps
- I did not find primary Indie Hackers data on revenue distribution. The "most earn $0" claims come from content-marketing sites.
- I did not confirm the Sensor Tower numbers against the original report, which is paywalled (The Information).
- I found no data specific to niche B2B vertical SaaS (e.g., vending-operator software).

## 4. Costs of AI coding tools (late 2026)

### Takeaway
A non-programmer can build serious personal tools for about $20-$100 a month in AI subscriptions, plus $0 to low-double-digit hosting on free tiers. Prices were in flux in 2026, especially Cursor and Replit, so verify on official pricing pages before quoting.

### Cited Findings
- Claude: Free $0; Pro $20/mo; Max $100/mo (5x Pro usage); a $200/mo top tier (formerly "Max 20x," reportedly renamed "Ultra" in one source); Team $25/seat. Claude Code is included with Pro and Max but not Free. — [creditforstartups.com pricing roundup](https://creditforstartups.com/pricing); [justinmckelvey.com, Claude Code pricing](https://justinmckelvey.com/blog/claude-code-pricing). Naming of the top tier is inconsistent across sources.
- Cursor: reportedly restructured in Oct 2026 into Plus at $8/mo (Grok models only) and Premium at $30/mo (third-party models billed at API list price), with legacy Pro subscribers keeping $20. Older sources list Pro at $20. — [flowrushtech](https://flowrushtech.com/pricing/ai-coding-tools/); [aicomparison.ai](https://aicomparison.ai/ai-coding-tools-pricing-comparison/). Conflicting, so verify.
- Lovable: Pro from $25/mo for 100 credits, and the free plan has daily credits. Bolt: Pro $25/mo, and the free tier is about 1M tokens a month. — [masaischool](https://www.masaischool.com/blog/best-vibe-coding-tools/); [limitdex](https://limitdex.com/)
- Replit: Core is listed at $20 or $25/mo, with one source saying it includes $25 of Agent credits. The free Starter plan is reportedly closed to new builders. — [justinmckelvey.com, Replit pricing](https://justinmckelvey.com/blog/replit-pricing); [Autonomi](https://www.autonomi.dev/blog/ai-coding-tools-pricing-guide-2026)
- Credit-meter tools (Replit, Lovable) can cost well beyond the base price through usage overages. — [justinmckelvey.com, AI stack cost sheet](https://justinmckelvey.com/ai-stack-cost-sheet)

### Inferences
- The cost of *building* is now about the price of one or two SaaS subscriptions a month. For a small business owner, the main cost is time (hours prompting, testing and debugging), not money. That supports point (b): building is rarely cheaper in dollars than a $30/mo SaaS once your hours are counted. The win is fit and ownership.

### Gaps
- I did not fetch official pricing pages (anthropic.com/pricing, cursor.com/pricing, lovable.dev/pricing, supabase.com/pricing). Supabase, Vercel and Netlify free-tier limits as of Dec 2026 were not verified.
- No current per-token API price list for Claude models was verified in this session.

## 5. Hidden costs, "the last 20%," and AI code quality

### Takeaway
The evidence on AI productivity is mixed. METR's 2025 RCT found experienced developers were 19% slower with AI while believing they were 20% faster. METR has since called that result historical, and its 2026 redo was inconclusive. GitClear measures rising duplication and churn in AI-era code, which points to higher maintenance burden. Selling software adds support, uptime and edge-case costs that personal use avoids.

### Cited Findings
- MEASURED (METR, July 2025 RCT): 16 experienced open-source developers, 246 tasks averaging about 2 hours. With AI they took 19% *longer*. They had predicted a 24% speed-up and afterward believed AI had made them 20% faster. — [METR paper, arXiv 2507.09089](https://arxiv.org/pdf/2507.09089); [TechCrunch, Jul 11, 2025](https://techcrunch.com/2025/07/11/ai-coding-tools-may-not-speed-up-every-developer-study-shows)
- METR update (Feb 24, 2026): METR now labels the 2025 result historical. A new, larger study showed "some evidence of speedup," but selection effects make its central estimate unreliable, partly because developers refused to work without AI. A redesign is planned. — [METR blog](https://metr.org/blog/2026-02-24-uplift-update/); [TechCrunch, May 29, 2026](https://techcrunch.com/2026/05/29/coders-are-refusing-to-work-without-ai-and-that-could-come-back-to-bite-them/)
- MEASURED (GitClear 2026 "Maintainability Gap," 623M changes, 2023-2026): within-commit copy/paste up 41%, duplicated code blocks up 81% (40.3 to 73.0 per million changed lines), error-masking constructs up 47%, and two-week code churn up 15%. — [GitClear](https://gitclear.com/the_ai_code_quality_maintainability_gap)
- MEASURED (GitClear 2025 report, 211M lines, 2020-2024): duplicated code blocks rose eightfold in 2024, and 2024 was the first year copy/paste exceeded refactoring ("moved" code). — [The New Stack](https://thenewstack.io/ai-coding-duplication-rose/); [DevClass](https://www.devclass.com/ai-ml/2025/02/20/ai-is-eroding-code-quality-states-new-in-depth-report/1626250)
- Counterpoint: Google DORA reported that AI adoption was associated with a 3.4% improvement in code quality, but with reduced delivery stability. GitKraken reports 9x higher churn among regular AI users (different method). — [The New Stack](https://thenewstack.io/ai-coding-duplication-rose/); [GitKraken report](https://www.gitkraken.com/reports/ai-multiplie=)
- Classic data on maintenance share: see section 1.

### Inferences
- The perception gap (feeling 20% faster while being 19% slower) is a strong on-camera hook about self-deception in building. It ties to the "more hours building than prospecting" admission.
- Higher duplication and churn mean AI-built code is cheap to write but costlier to keep. That matters a lot if you sell the software (support, bug reports, uptime commitments) and much less for a personal tool you can rewrite.

### Gaps
- I found no rigorous study of the support or customer-service burden for micro-SaaS sellers. It is an anecdotal topic.
- I did not research Stanford's "Do Users Write More Insecure Code with AI Assistants?" (Perry et al., 2022/23) in this session.

## 6. Security of AI-built apps

### Takeaway
Measured data shows most deployed vibe-coded apps have exploitable flaws: an arXiv audit found 91% of 200 apps vulnerable, with access control the top category. High-profile incidents (Lovable RLS CVE-2025-48757, the Tea app breach) show the typical failure is a misconfigured database exposed to the public. The low-risk zone is internal tools with no third-party customer data, no payments and no public endpoints.

### Cited Findings
- MEASURED: arXiv 2606.23130, "Understanding the (In)Security of Vibe-Coded Applications." The authors collected 9,041 open-source apps built with agents such as Claude Code and Lovable, then audited 200 publicly deployed apps and found 1,186 vulnerabilities. 182 of the 200 apps (91.0%) had at least one vulnerability. 65.77% of the *vulnerabilities* (not apps) were rated Critical or High, concentrated in broken access control, injection and authentication failures. — [arXiv abstract](https://arxiv.org/abs/2606.23130); [HTML v4](https://arxiv.org/html/2606.23130v4). Verified via search snippets of the arXiv pages, because arxiv.org could not be fetched directly from this session. One commentator notes that 200 apps is a small sample. — [DEV Community](https://dev.to/itshayder/vibe-coding-are-hackers-having-their-best-era-yetwhat-the-research-found-2fe1)
- Related: "Threat Landscape of Vibe Coding and the Road to Secure Autonomy" (arXiv 2611.21822). — [arXiv](https://arxiv.org/html/2611.21822v1)
- CVE-2025-48757 (Lovable): insufficient Supabase Row-Level Security in Lovable-generated sites (through Apr 15, 2025) let unauthenticated attackers read or write arbitrary tables. Severity is rated critical (9.3 in one database), and the CVE is marked "disputed" by the vendor. It was found Mar 20, 2025 by Matt Palmer and reportedly exposed 170+ apps (303 open endpoints, figure unverified). — [NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-48757); [Superblocks](https://www.superblocks.com/blog/lovable-vulnerabilities)
- Tea app (July 2025, older fact): a misconfigured, publicly accessible Firebase storage bucket exposed about 72,000 images (about 13,000 selfies and ID photos, about 59,000 from posts and messages). A second leak exposed about 1.1M DMs. The bucket was found by 4chan users on Jul 25, 2025, while Tea was #1 on the App Store. — [NBC News](https://www.nbcnews.com/tech/social-media/tea-app-hacked-13000-photos-leaked-4chan-call-action-rcna221139); [Simon Willison](https://simonwillison.net/2025/Jul/26/official-statement-from-tea/); [SC World](https://www.scworld.com/brief/more-tea-app-user-info-spilled-in-new-leak)
- Caution: the "Tea was vibe-coded" link is journalistic speculation (HackRead, Decrypt), not confirmed by Tea. The legacy database predates the vibe-coding era (early 2024 and before). — [HackRead](https://hackread.com/tea-app-breach-women-dating-platform-user-images-leak); [Decrypt](https://decrypt.co/?p=331961)

### Inferences
- Lower-risk build profile for a solo owner: single user or a small trusted team, no customer PII, no payment handling (use Stripe-hosted checkout if needed), authentication in front of everything, database RLS on, and secrets kept out of client code. Selling software to strangers moves you straight into the risk zone the 91% figure describes.
- Do NOT say on camera "Tea was vibe-coded." Say "a misconfigured database, the same class of mistake AI tools make by default."

### Gaps
- No 2026 incident with confirmed AI-generated root cause was verified in this session beyond the CVE.
- I could not read the arXiv paper's per-platform breakdown (Lovable vs Bolt vs Claude Code) because arxiv.org was blocked.

## 7. Personal software / home-cooked software trend

### Takeaway
There is a coherent intellectual lineage for "build for yourself": Robin Sloan's "An app can be a home-cooked meal" (2020) and Maggie Appleton's "barefoot developers" (2024). In 2025-26 commentary, AI has pushed the cost of bespoke software below the "market of one" threshold. This is mostly essay and opinion, not measured data.

### Cited Findings
- Robin Sloan (2020) built a messaging app only for his family and framed it as a home-cooked meal, not a product. In a late-2025 update he said he hadn't changed it since. (Sloan's own essay is at robinsloan.com; summary via secondary coverage.) — [mrkaran.dev, AI and home-cooked software](https://mrkaran.dev/posts/ai-home-cooked-software/)
- Maggie Appleton, "Home-Cooked Software and Barefoot Developers" (Local-First Conf talk, 2024): non-professionals building tools for their own communities, by analogy to China's "barefoot doctors." She has argued that LLMs make this possible. — [maggieappleton.com](https://maggieappleton.com/home-cooked-software)
- OPINION (2026): AI agents have pushed the cost of bespoke software below the threshold where a market of one makes economic sense. Personal software is becoming "a consumable, not a product." — [Azathought](https://www.azathought.com/personal-software/); [Tekcrispy](https://tekcrispy.net/artificial-intelligence/personal-software-is-becoming-a-consumable-not-a-product/)
- tldraw, "What's worth building when code is disposable?" — [tldraw blog](https://tldraw.dev/blog/disposable-software)
- Counterpoint (OPINION): bespoke apps have no support line. You are the support team. — [Tekcrispy](https://tekcrispy.net/artificial-intelligence/personal-software-is-becoming-a-consumable-not-a-product/)

### Inferences
- This lineage gives the video a respectable frame for point (b). The value of home-cooked software is fit, ownership and skill, not savings. That matches Sloan's framing: he valued it for being exactly what his family needed, not for being cheap.
- The 2026 "disposable software" idea answers the maintenance objection: if a personal tool breaks, you can regenerate it. That works only for low-stakes, single-user tools, which links back to section 6.

### Gaps
- I found no survey data quantifying how many small business owners build their own tools with AI.
- Sloan's original essay was not fetched directly. Its URL should be robinsloan.com/notes/home-cooked-app/ (verify).
