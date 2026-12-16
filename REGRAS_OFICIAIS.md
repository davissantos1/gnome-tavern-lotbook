# Official rules summary — Gnome Tavern Hackathon

**Sources:** official DoraHacks event page, checked read-only in the browser on 2026-12-13: <https://dorahacks.io/hackathon/gnome-tavern/detail>; official Gno.land account updates from 2026-12-14 and 2026-12-15, mirrored at <https://www.teapawt.org/_gnoland> (official account: <https://x.com/_gnoland>). Rechecked 2026-12-15 21:54 UTC against the organizer's latest reminder. The final deadline remains December 18, 2026 at 01:00 UTC. The second and final GNOT screening cutoff is December 16, 2026 at 01:00 UTC, with the batch due by 13:00 UTC. The organizer says Onyx GPAS, RPC and faucet are operational again. Recheck immediately before release because the organizer may change dates, awards or eligibility.

**Infrastructure update checked 2026-12-16 01:42 UTC:** the official
`@_gnoland` timeline now reports mainnet v1.9.0 resumed after the Dec 15
upgrade, while gnoweb, RPC, and the indexer may remain temporarily unavailable
as infrastructure is deployed and tested. This may explain intermittent
mainnet checks, but does not prove the cause of this project's failed DNS
lookup. Source: <https://www.teapawt.org/_gnoland> (latest post observed at
01:42 UTC, lines 50–54). Recheck the official timeline and endpoints before
simulation or deployment.

**Organizer:** GnoLand (BVI) Limited. DoraHacks hosts the event but is not its sponsor. This is a global, online hackathon with no required theme.

## Deadline and release timeline

| Event | UTC | BRT (UTC−3) |
|---|---:|---:|
| Submissions opened | 2026-11-23 01:00 | 2026-11-22 22:00 |
| Second and final GNOT deployment-funding batch cutoff for initial screening | 2026-12-16 01:00 | 2026-12-15 22:00 |
| Second and final GNOT batch sent | 2026-12-16 13:00 | 2026-12-16 10:00 |
| Submission deadline | 2026-12-18 01:00 | **2026-12-17 22:00** |
| Judging | 2026-12-18 to 2026-12-21 | same dates |
| Winners announced and contacted for KYC | 2026-12-21 | same date |
| KYC deadline for winners | 2026-12-22 | same date |
| Prize payments | 2026-12-23 to 2026-12-24 | same dates |

## December 15 final GNOT batch reminder

The official Gno.land account reiterated that the second and final GNOT batch
cutoff is December 16 at 01:00 UTC and payment is due by 13:00 UTC. To qualify,
a build must already be submitted on DoraHacks, pass testnet GPAS, and pass
initial screening by the cutoff. Funds go to the testnet deployment address,
one payment per address. The organizer will not separately announce selected
builds; builds that do not receive GNOT are not eligible for prizes. Packages
waiting in the Onyx GPAS queue should be deployed and submitted before the
cutoff. The organizer says Onyx GPAS, RPC and faucet are back to normal and
parked packages are being processed. The final submission deadline remains
December 18 at 01:00 UTC.

Source: official account timeline, mirrored at
<https://www.teapawt.org/_gnoland> (post captured at lines 52–55 and 129–133);
organizer's DoraHacks event page: <https://dorahacks.io/hackathon/gnome-tavern/detail>.
This does not confirm Lotbook's own build selection, GPAS status or funding.

## December 14 eligibility and GPAS update

The official Gno.land update says all parked mainnet packages were expected to
be published on December 14, and that packages passing mainnet GPAS would be
published automatically starting December 15. It says a build that did not
receive GNOT was not selected for the next review and would not be eligible for
prizes. The same update still lists a second GNOT batch cutoff on December 16 at
01:00 UTC and final distribution by 13:00 UTC. Because these statements leave an
eligibility question for an improved/new BUIDL, do not infer that a live Onyx
package alone restores prize eligibility. The owner must verify the build's
selection/GPAS state in DoraHacks and ask the organizer if the status is unclear.

The update also says no approval request is needed for a mainnet package that
passes GPAS, and that a deployed build's mainnet URL and realm/package path must
be added at the top of its DoraHacks Details before the deadline.

## Submission requirements

By the deadline, a build must have:

- A live Gno.land testnet deployment and link.
- A live Gno.land mainnet deployment. Add the mainnet link and package path at the top of the build's Details.
- A public repository containing a genuine Gno component, such as a realm or package.
- A README explaining what the project does and how to use it.
- A video showing the project working.
- A short project description.

Mockups, slides, concepts without deployed code, projects without a genuine Gno component, and duplicate, copied or mass-generated entries are ineligible. Project names cannot start with “Gno” or use branding that implies an official connection to Gno.land. **Lotbook** satisfies the naming rule.

The newest build replaces an earlier one. The page says builds that did not receive GNOT may submit an improved version as a new build; only the newest submission is judged.

## December 11 mainnet update and funding

The official update says the organizer completed an initial internal scoring and sent an initial batch of GNOT to the testnet deployer address for selected builds. Receiving that GNOT means a build passed initial screening and moved to core-team review. Selected teams must use the same key on mainnet, then add the mainnet link and realm/package path in the build Details by the submission deadline.

The page gives the selected-team update path as **My BUIDLs → build → Edit → Details**. Add the mainnet link and realm/package path at the top, then save before the deadline. It says an improved submission can be added as a new build if the first build did not receive GNOT; only the newest build is judged.

The organizer plans one more and final GNOT batch by 2026-12-16 13:00 UTC. A build must pass GPAS and initial screening by 2026-12-16 01:00 UTC for that batch. This creates a two-stage path: submit the eligible Onyx build, public repository and demo early enough for screening; if selected/funded, deploy to mainnet using the same key and edit the existing build Details before the final deadline. No further batch is planned; later builds need to obtain mainnet GNOT independently.

Mainnet deployment is permanent. The organizer directs builders to use chain ID `gnoland-1`, RPC `https://rpc.gno.land/`, and the same key that deployed the build on testnet. Gno.land documentation checked on 2026-12-11 lists mainnet as having no faucet. Its [Getting Started guide](https://docs.gno.land/builders/getting-started/) says transfers, which were locked at launch, have since been unlocked by GovDAO. A deployment still requires a funded account with unlocked GNOT. Before signing, query the live account balance, current gas price, current storage-deposit parameter, and run `gnokey maketx addpkg -simulate only` against the exact package path and sources. The source package path cannot be deleted; use the simulation's fee and deposit output, not a copied testnet estimate. The [gas-fee guide](https://docs.gno.land/resources/gas-fees/) defines simulation output as `HEIGHT: 0` with an empty transaction hash and defines `TOTAL TX COST` as gas fee plus storage deposit. The `-max-deposit` flag caps the storage deposit that may be locked; it is not itself the amount charged. The current networks page still notes the launch restriction, so the Getting Started update is the specific source for its subsequent unlock.

Onyx testnet is `onyx-1` at `https://rpc.onyx.testnets.gno.land:443`. Mainnet is `gnoland-1` at `https://rpc.gno.land:443`. The official documentation lists the Onyx network as the current testnet and says it follows mainnet releases.

## Prize and judging

The page currently lists a US$40,000 pool: US$10,000 in upfront awards (US$2,000 first place, US$1,000 second place, and fourteen US$500 Builder Awards) plus up to US$30,000 in Builder Retention Prizes. Awards are paid in GNOT at market price; USDC may be used where legally required. The organizer may award fewer prizes or none. Each project can receive at most one upfront award.

Judging weights: technical quality 40%, user appeal 20%, creativity 20%, and documentation/demo 20%. Missing a working deployment, public repository or genuine Gno use can disqualify a build. Judges' decisions are final.

Retention awards are discretionary, require the project to remain live on mainnet with active development, usage, adoption and community activity, and are not guaranteed. Team-funded wallets do not count toward usage.

## Eligibility, ownership and terms

Individuals and teams worldwide may enter if they are at least 18 or the age of majority where they live. Sanctions screening excludes restricted jurisdictions and listed persons; all team members must qualify. Pseudonymous entry is allowed. Winners must complete KYC before payment and may be asked for tax documentation, such as W-8BEN for a non-US individual. The user must provide any identity, tax or KYC information; never infer it.

Projects started before the hackathon may enter if they meet the requirements. The creator keeps project ownership; there is no equity, assignment or exclusivity. Submission grants the organizer a nonexclusive license to show the name, description, screenshots, demo and repository link for judging and event promotion. Code deployed to Gno.land is also subject to the network interaction terms and contributor license agreement described by the organizer.

Plagiarism, malicious code, harassment, manipulated usage figures or false information can disqualify a build. The organizer may change the rules, dates, prizes or award count. Full terms are on the official page and are governed by British Virgin Islands law. Recheck them before release.

## Official technical references

- Gno network endpoints and chain IDs: <https://docs.gno.land/resources/gnoland-networks/>
- Onyx testnet faucet: <https://faucet.gno.land>
- Gno development environment: <https://docs.gno.land/resources/gnodev/>
- Gno.land gnoweb: <https://gno.land>
- Storage deposits and live default parameter: <https://docs.gno.land/resources/storage-deposit/>
- Gno.land Discord: <https://discord.gg/gnoland>
