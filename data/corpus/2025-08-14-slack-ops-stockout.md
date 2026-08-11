---
doc_id: doc_011
title: "#vanya-ops - stockout thread"
source_type: slack_thread
source_system: slack
brand: vanya
domain: ops
authored_by: p_meera
occurred_on: 2025-08-14
acl_groups: ["g_vanya", "g_sourcing"]
sensitivity: brand_confidential
synthetic: true
---

# #vanya-ops

**14 August 2025**

**Meera Joshi** 09:42
hair oil 200ml is out on marketplace. we're showing unavailable since yesterday
evening.

**Arjun Mehta** 09:48
how long until we're back

**Meera Joshi** 09:51
Meridian PO 4471 was due 28 July. still not dispatched. they're now saying "week of
18 Aug" which would put us at ~19 Aug back in stock assuming nothing else slips.

**Arjun Mehta** 09:53
that's 12 days out of stock at peak. what's the sell-through hit

**Meera Joshi** 10:02
rough estimate ~1400 units based on the trailing 4-week rate. plus we lose ranking
on the marketplace listing which takes longer to recover than the stock does.

**Sameer Bhatt** 10:15
we should pause the acquisition spend pointing at that SKU, we're paying to send
traffic to an unavailable PDP

**Arjun Mehta** 10:16
agreed, pause it

**Meera Joshi** 10:31
this is the third slip from Meridian this quarter. Q1 average was 34 days against a
21 day quote. I've been flagging it on the scorecard since May.

**Priya Raghavan** 11:04
I've seen the scorecard. Let's not fix this in the thread - putting a proper supplier
review on the calendar. This is a contract decision, not an expediting problem.

**Meera Joshi** 11:06
👍 will pull the full delivered-lead-time history for it

**Arjun Mehta** 11:09
also can we note somewhere that we took the Meridian decision on unit cost. we saved
~12% per kg and it has now cost us a stockout and a deferred serum launch. I don't
want us to forget that when the next supplier decision comes up.
