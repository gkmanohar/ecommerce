User clicks PayPal → createOrder() → POST /paypal/create-order/
                                     └─ OAuth2 token → PayPal /v2/checkout/orders
                                     └─ returns {id} to JS SDK
                  → PayPal popup opens (buyer logs in + approves)
                  → onApprove() → POST /paypal/capture/<id>/
                                  └─ OAuth2 token → PayPal /v2/.../capture
                                  └─ status == COMPLETED?
                                  └─ create Order + OrderItems in DB
                                  └─ clear cart
                                  └─ redirect → /order/success/<id>/