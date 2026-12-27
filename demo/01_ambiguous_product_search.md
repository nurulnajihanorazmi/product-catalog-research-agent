
# Demo 1: Ambiguous Product Search and Clarification

## Objective
Demonstrate how the agent handles ambiguous product searches by presenting multiple candidates and waiting for the user's selection.

## Conversation

**User:**
Find me a bolt.

**Agent:**
Which one do you want to know more about? Please select by ID or name.

**User:**
I choose P-0009.

**Agent:**
The Hex Bolt M16 x 80mm (ID: P-0009, Code: FST-HB-M16X80) is a Grade 8.8 zinc-plated hexagon head bolt for heavy bracketry. It costs RM4.10 per piece. There are 95 pieces in stock.

Would you like to add this to your shortlist? Please specify the quantity.

## Verified Result

- The search engine identified an ambiguous query.
- The agent requested clarification instead of automatically selecting a product.
- The user's selected product was retrieved from the catalog.
- The `selected_product` state was updated with product P-0009.
- The shortlist remained unchanged.
