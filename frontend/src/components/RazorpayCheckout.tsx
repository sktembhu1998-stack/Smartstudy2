import { apiRequest } from "../api/client";

declare global {
  interface Window {
    Razorpay: any;
  }
}

export async function initiateRazorpayPayment(
  planCode: string,
  onSuccess: () => void,
  onError: (msg: string) => void
) {
  try {
    const orderData = await apiRequest<{
      order_id: string;
      amount: number;
      currency: string;
      key_id: string;
      plan: { name: string };
      prefill: { name: string; email: string; contact: string };
    }>("/api/payments/create-order", {
      method: "POST",
      body: JSON.stringify({ plan_code: planCode }),
    });

    if (!window.Razorpay) {
      onError("Razorpay checkout SDK failed to load. Check internet connection.");
      return;
    }

    const rzp = new window.Razorpay({
      key: orderData.key_id,
      amount: orderData.amount,
      currency: orderData.currency,
      name: "SMART STUDY 2",
      description: orderData.plan.name,
      order_id: orderData.order_id,
      prefill: orderData.prefill,
      theme: { color: "#4F46E5" },
      handler: async (response: {
        razorpay_order_id: string;
        razorpay_payment_id: string;
        razorpay_signature: string;
      }) => {
        try {
          await apiRequest("/api/payments/verify", {
            method: "POST",
            body: JSON.stringify(response),
          });
          onSuccess();
        } catch (err: any) {
          onError(err.message || "Payment signature verification failed.");
        }
      },
      modal: {
        ondismiss: () => onError("Payment cancelled before completion."),
      },
    });
    rzp.open();
  } catch (err: any) {
    onError(err.message || "Unable to initiate payment.");
  }
}
