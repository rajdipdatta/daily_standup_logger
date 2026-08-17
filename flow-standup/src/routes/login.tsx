import { createFileRoute } from "@tanstack/react-router";
import { LoginForm } from "@/components/auth/login-form";

export const Route = createFileRoute("/login")({
  head: () => ({ meta: [{ title: "Sign in — Standup Logger" }] }),
  component: LoginPage,
});

function LoginPage() {
  return (
    <div className="min-h-screen grid place-items-center bg-gradient-to-br from-background via-background to-secondary px-4 py-12">
      <LoginForm />
    </div>
  );
}
