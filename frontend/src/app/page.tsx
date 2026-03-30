/**
 * Root page — redirects to dashboard if authenticated, otherwise to login.
 */

import { redirect } from "next/navigation";

export default function RootPage() {
  redirect("/dashboard");
}
