import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router";
import { apiClient } from "../../api/runtime";
import { useAuth } from "../../auth/AuthProvider";
import { Button, Card, Input } from "../components/ui";

type TestPlan = { expiresAt: string | null };

export default function TestBilling() {
  const { user } = useAuth();
  const [code, setCode] = useState("");
  const client = useQueryClient();
  const queryKey = ["test-billing", user?.id];
  const plan = useQuery({
    queryKey,
    queryFn: () => apiClient.request<TestPlan>("/test-billing"),
  });
  const update = useMutation({
    mutationFn: (giftCode?: string) => apiClient.request<TestPlan>(
      giftCode === undefined ? "/test-billing/checkout" : "/test-billing/redeem",
      giftCode === undefined ? { method: "POST" } : {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: giftCode }),
      },
    ),
    onSuccess: (data) => {
      client.setQueryData(queryKey, data);
      setCode("");
    },
  });

  const error = update.error ?? plan.error;

  return (
    <main className="mx-auto max-w-lg px-5 py-12">
      <Link to="/pricing" className="font-semibold underline">Bảng giá</Link>
      <Card className="mt-4 space-y-5 p-6">
        <h1 className="text-2xl font-bold">Thử nghiệm BKQuiz Pro</h1>
        <p>Thanh toán mô phỏng. Không thu tiền và không yêu cầu thông tin thẻ.</p>
        {plan.isPending && <p role="status">Đang kiểm tra gói thử nghiệm…</p>}
        {plan.isSuccess && (
          <p role="status">{plan.data.expiresAt
            ? `Pro thử nghiệm có hiệu lực đến ${new Date(plan.data.expiresAt).toLocaleString("vi-VN")}.`
            : "Chưa kích hoạt Pro thử nghiệm."}</p>
        )}
        {error && <p role="alert">{error.message}</p>}
        <Button disabled={!plan.isSuccess || update.isPending} onClick={() => update.mutate(undefined)}>
          Mô phỏng thanh toán Pro
        </Button>
        <form className="space-y-2" onSubmit={(event) => {
          event.preventDefault();
          update.mutate(code.trim());
        }}>
          <label className="block font-semibold" htmlFor="test-gift-code">Mã quà tặng</label>
          <Input id="test-gift-code" value={code} maxLength={128} required
            onChange={(event) => setCode(event.target.value)} />
          <Button type="submit" disabled={!plan.isSuccess || !code.trim() || update.isPending}>
            Đổi mã quà tặng
          </Button>
        </form>
      </Card>
    </main>
  );
}
