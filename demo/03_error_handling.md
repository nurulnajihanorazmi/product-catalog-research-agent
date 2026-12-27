
# Demo 3: Graceful Error Handling

## Objective
Demonstrate how the agent handles an invalid product ID without inventing product information or suggesting unrelated products.

## Conversation

**User:**
Show me the details for product P-9999.

**Agent:**
I'm sorry, but the product with ID P-9999 could not be found in our catalogue. Please check the product ID and try again.

## Verified Result

- The agent recognised the explicit product ID lookup.
- The `get_product_details` tool checked the catalogue.
- The catalogue returned a ProductNotFound error.
- The agent communicated the error clearly.
- No unrelated products were suggested.
- The `selected_product` state remained None.
- The shortlist remained empty.
