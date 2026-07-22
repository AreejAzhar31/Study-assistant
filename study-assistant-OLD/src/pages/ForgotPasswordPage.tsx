import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link } from "react-router-dom";
import { useState } from "react";
import { MailCheck } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { forgotPasswordSchema, type ForgotPasswordFormValues } from "@/lib/validation";
import { requestPasswordReset } from "@/services/authService";

export default function ForgotPasswordPage() {
  const [sent, setSent] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    getValues,
    formState: { errors },
  } = useForm<ForgotPasswordFormValues>({ resolver: zodResolver(forgotPasswordSchema) });

  const onSubmit = async (values: ForgotPasswordFormValues) => {
    setSubmitting(true);
    await requestPasswordReset(values.email);
    setSubmitting(false);
    setSent(true);
  };

  if (sent) {
    return (
      <AuthLayout title="Check your email" subtitle="We've sent reset instructions to your inbox.">
        <div className="rounded-xl border border-teal-100 bg-teal-100/50 p-5 text-center">
          <MailCheck className="mx-auto mb-2 text-teal-600" size={28} />
          <p className="text-sm text-ink-700">
            If an account exists for <span className="font-semibold">{getValues("email")}</span>, a reset link is on
            its way.
          </p>
        </div>
        <Link to="/login" className="mt-6 block text-center text-sm font-medium text-ink-900 hover:underline">
          Back to log in
        </Link>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout title="Reset your password" subtitle="Enter your email and we'll send you a reset link.">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        <Input label="Email" type="email" placeholder="you@school.edu" autoComplete="email" error={errors.email?.message} {...register("email")} />
        <Button type="submit" className="w-full" isLoading={submitting}>
          Send reset link
        </Button>
      </form>
      <p className="mt-6 text-center text-sm text-ink-500">
        Remembered it?{" "}
        <Link to="/login" className="font-medium text-ink-900 hover:underline">
          Log in
        </Link>
      </p>
    </AuthLayout>
  );
}
