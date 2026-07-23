import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link, useNavigate } from "react-router-dom";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { Input } from "@/components/ui/Input";
import { Checkbox } from "@/components/ui/Checkbox";
import { Button } from "@/components/ui/Button";
import { registerSchema, type RegisterFormValues } from "@/lib/validation";
import { useAuth } from "@/context/AuthContext";

export default function RegisterPage() {
  const { register: registerUser, isLoading, error } = useAuth();
  const navigate = useNavigate();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterFormValues>({ resolver: zodResolver(registerSchema), defaultValues: { agreeToTerms: false } });

  const onSubmit = async (values: RegisterFormValues) => {
    await registerUser(values.name, values.email, values.password);
    navigate("/dashboard");
  };

  return (
    <AuthLayout title="Create your account" subtitle="Start building study packs from your own notes and readings.">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        <Input label="Full name" placeholder="Amina Raza" autoComplete="name" error={errors.name?.message} {...register("name")} />
        <Input label="Email" type="email" placeholder="you@school.edu" autoComplete="email" error={errors.email?.message} {...register("email")} />
        <Input
          label="Password"
          type="password"
          placeholder="At least 8 characters"
          autoComplete="new-password"
          hint="Use 8+ characters with a number and an uppercase letter."
          error={errors.password?.message}
          {...register("password")}
        />
        <Input
          label="Confirm password"
          type="password"
          placeholder="Repeat your password"
          autoComplete="new-password"
          error={errors.confirmPassword?.message}
          {...register("confirmPassword")}
        />
        <Checkbox label="I agree to the Terms of Service and Privacy Policy" error={errors.agreeToTerms?.message} {...register("agreeToTerms")} />

        {error && <p className="rounded-lg bg-coral-100 px-3 py-2 text-sm text-coral-600">{error}</p>}

        <Button type="submit" className="w-full" isLoading={isLoading}>
          Create account
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-ink-500">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-ink-900 hover:underline">
          Log in
        </Link>
      </p>
    </AuthLayout>
  );
}
