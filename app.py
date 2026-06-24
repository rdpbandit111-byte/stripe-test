import os
from flask import Flask, jsonify, request, send_from_directory
import stripe
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Stripe without guessing the API version
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

# Set up Flask app to serve static files from the 'public' folder
app = Flask(__name__, static_folder='public', static_url_path='')

@app.route('/')
def index():
    """Serve the main landing page."""
    return send_from_directory('public', 'index.html')

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """Handle creating the product and the checkout session."""
    try:
        # 1. Create product and price (Step 1 of blueprint)
        product = stripe.Product.create(
            name='Example Product',
            default_price_data={
                'currency': 'usd',
                'unit_amount': 2000, # $20.00 represented in cents
            },
        )

        # 2. Create Checkout Session using the product's default price (Step 2)
        session = stripe.checkout.Session.create(
            line_items=[{
                'price': product.default_price,
                'quantity': 1,
            }],
            mode='payment',
            success_url='http://localhost:4242/success.html',
            cancel_url='http://localhost:4242/cancel.html',
        )

        # Send the session URL back to the frontend to trigger the redirect
        return jsonify({'url': session.url})

    except Exception as e:
        print("Error creating session:", str(e))
        return jsonify(error=str(e)), 500

@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint to listen for checkout confirmation."""
    payload = request.get_data(as_text=True)

    try:
        import json
        event = stripe.Event.construct_from(
            json.loads(payload), stripe.api_key
        )
    except ValueError as e:
        # Invalid payload
        return 'Invalid payload', 400

    # Handle the specific blueprint event
    if event.type == 'checkout.session.completed':
        session = event.data.object
        print(f"🔔 Payment successful for Checkout Session: {session.get('id')}")

    return jsonify(success=True)

if __name__ == '__main__':
    print('Test site running at http://localhost:4242')
    app.run(port=4242)
