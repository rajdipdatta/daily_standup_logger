import { Link, useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import { useStore } from "@/lib/mock-store";
import { apiClient } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card } from "@/components/ui/card";
import { toast } from "sonner";

export function LoginForm() {
  const navigate = useNavigate();
  const setUser = useStore((s) => s.setUser);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!email || !/.+@.+\..+/.test(email)) return setError("Please enter a valid email address");
    if (!password) return setError("Please enter your password");
    setLoading(true);
    
    try {
      const response = await apiClient.login(email, password);
      apiClient.setToken(response.accessToken);
      localStorage.setItem("auth_token", response.accessToken);
      
      // Store user in mock store for now (can be replaced with context/zustand)
      setUser(response.user);
      
      toast.success(`Welcome back, ${response.user.fullName}`);
      const home = response.user.roles.includes("developer")
        ? "/dashboard"
        : response.user.roles.includes("pm")
          ? "/team"
          : "/admin/users";
      navigate({ to: home });
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : "Login failed. Please try again.";
      setError(errorMsg);
      toast.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="w-full max-w-md p-8 space-y-6">
      <div className="space-y-2 text-center">
        <div className="mx-auto h-10 w-10 rounded-xl bg-primary text-primary-foreground grid place-items-center font-bold">
          DSL
        </div>
        <h1 className="text-2xl font-semibold tracking-tight">Sign in to Standup Logger</h1>
        <p className="text-sm text-muted-foreground">Connect to your account to manage your team's daily standups.</p>
      </div>
      <form className="space-y-4" onSubmit={submit}>
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <Label htmlFor="password">Password</Label>
            <Link to="/forgot-password" className="text-xs text-primary hover:underline">
              Forgot password?
            </Link>
          </div>
          <Input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        </div>
        {error && (
          <div className="rounded-md border border-destructive/40 bg-destructive/5 px-3 py-2 text-sm text-destructive">
            {error}
          </div>
        )}
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? "Signing in…" : "Sign in"}
        </Button>
      </form>
    </Card>
  );
}
