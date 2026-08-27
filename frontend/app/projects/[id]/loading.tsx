export default function ProjectDetailLoading() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <div className="rounded-xl border p-6">
        <div className="h-6 w-56 animate-pulse rounded-md bg-muted" />
        <div className="mt-2 h-4 w-32 animate-pulse rounded-md bg-muted" />
        <div className="mt-8 flex flex-col gap-2">
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className="h-6 animate-pulse rounded-md bg-muted/50" />
          ))}
        </div>
      </div>
    </div>
  );
}
