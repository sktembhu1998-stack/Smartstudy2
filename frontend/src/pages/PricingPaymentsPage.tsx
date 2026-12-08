import React, { useEffect, useState } from "react";
import { CheckCircle2, CreditCard } from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { initiateRazorpayPayment } from "../components/RazorpayCheckout";
import { Plan } from "../types";

export const PricingPaymentsPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const [plans, setPlans] = useState<Plan[]>([]);
  const [history, setHistory] = useState<{ orders: any[]; memberships: any[] }>({ orders: [], memberships: [] });
  const [statusMsg, setStatusMsg] = useState("");
  const [errMsg, setErrMsg] = useState("");

  const loadData = () => {
    apiRequest<{ plans: Plan[] }>("/api/payments/plans").then((d) => setPlans(d.plans));
    apiRequest<{ orders: any[]; memberships: any[] }>("/api/payments/history").then((d) => setHistory(d));
  };

  useEffect(() => { loadData(); }, []);

  const handlePay = (planCode: string) => {
    setStatusMsg("");
    setErrMsg("");
    initiateRazorpayPayment(
      planCode,
      async () => {
        setStatusMsg("Payment verified! Your membership is now active.");
        await refreshUser();
        loadData();
      },
      (msg) => setErrMsg(msg)
    );
  };

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 space-y-10">
      <div className="text-center">
        <h1 className="text-3xl font-extrabold text-slate-900">Membership Plans</h1>
        <p className="mt-2 text-slate-600">Instant activation via Razorpay verified checkout.</p>
      </div>

      {statusMsg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 text-sm font-bold text-emerald-800">{statusMsg}</div>}
      {errMsg && <div className="rounded-xl bg-red-50 border border-red-200 p-4 text-sm font-bold text-red-700">{errMsg}</div>}

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {plans.map((p) => (
          <div key={p.code} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm flex flex-col justify-between">
            <div>
              <h3 className="text-lg font-bold text-slate-900">{p.name}</h3>
              <div className="mt-2 text-4xl font-extrabold text-blue-700">₹{p.amount_inr}</div>
              <p className="text-xs text-slate-500 mt-1">{p.days} days full access</p>
              <ul className="mt-4 space-y-2 text-xs text-slate-700">
                <li className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4 text-green-600" /> Unlimited Notes & PDFs</li>
                <li className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4 text-green-600" /> All Chapter & Mock Tests</li>
              </ul>
            </div>
            <button
              onClick={() => handlePay(p.code)}
              className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-2.5 text-sm font-bold text-white"
            >
              <CreditCard className="h-4 w-4" /> Pay ₹{p.amount_inr}
            </button>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border bg-white p-6 shadow-sm">
        <h2 className="text-xl font-extrabold text-slate-900">Payment History</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b text-xs uppercase text-slate-500">
                <th className="py-2">Order ID</th>
                <th className="py-2">Plan</th>
                <th className="py-2">Amount</th>
                <th className="py-2">Status</th>
                <th className="py-2">Date</th>
              </tr>
            </thead>
            <tbody>
              {history.orders.length === 0 && (
                <tr><td colSpan={5} className="py-4 text-center text-slate-500">No payments yet.</td></tr>
              )}
              {history.orders.map((o) => (
                <tr key={o.id} className="border-b last:border-0">
                  <td className="py-3 font-mono text-xs">{o.razorpay_order_id}</td>
                  <td className="py-3 font-semibold">{o.plan_code}</td>
                  <td className="py-3">₹{o.amount_inr}</td>
                  <td className="py-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold uppercase ${
                      o.status === "paid" ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-700"
                    }`}>{o.status}</span>
                  </td>
                  <td className="py-3 text-slate-500">{new Date(o.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
