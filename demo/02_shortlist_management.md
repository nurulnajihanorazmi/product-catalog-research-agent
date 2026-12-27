
# Demo 2: Multi-turn Shortlist Management

## Objective
Demonstrate how the agent maintains shortlist state across multiple conversation turns and merges quantities for duplicate products.

## Conversation

**User (Turn 1):**
Add 3 units of product P-0055 to my shortlist.

**Agent:**
Added 3 x WD-40/400ML to shortlist.

**User (Turn 2):**
Add 2 more units of P-0055.

**Agent:**
Added 2 x WD-40/400ML to shortlist.

**User (Turn 3):**
Show me my shortlist.

**Agent:**
Your current shortlist includes:
- 5 units of WD-40/400ML

The total price is RM120.00.

## Verified Result

- The agent successfully added the first 3 units.
- The second request added another 2 units.
- The custom reducer merged both entries into one product entry.
- The final quantity was 5 units.
- The total shortlist value was RM120.00 (5 x RM24.00).
