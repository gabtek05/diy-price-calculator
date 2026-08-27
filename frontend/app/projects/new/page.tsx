import { auth } from "@/auth";

import { NewProjectForm } from "./new-project-form";

export default async function NewProjectPage() {
  const session = await auth();

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-semibold">Nouveau projet</h1>
      <p className="text-muted-foreground">Choisissez le type de travaux à réaliser.</p>

      <div className="mt-6">
        <NewProjectForm token={session!.accessToken} />
      </div>
    </div>
  );
}
