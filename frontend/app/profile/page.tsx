import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

// Session-backed profile editing (email, delete account) lands in Phase 1.
export default function ProfilePage() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <Card>
        <CardHeader>
          <CardTitle>Profil</CardTitle>
          <CardDescription>Gérez votre compte.</CardDescription>
        </CardHeader>
        <CardContent />
      </Card>
    </div>
  );
}
