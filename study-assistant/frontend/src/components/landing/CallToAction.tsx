import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/Button";

export function CallToAction() {
  return (
    <section id="cta" className="mx-auto max-w-7xl px-6 py-24">
      <div className="dog-ear rounded-3xl bg-amber-400 px-8 py-16 text-center sm:px-16">
        <h2 className="font-display text-4xl font-semibold text-ink-950 sm:text-5xl">
          Your next study session starts here.
        </h2>
        <p className="mx-auto mt-4 max-w-md text-ink-800">
          Free to start. No credit card. Your first study pack is ready in minutes.
        </p>
        <Link to="/register" className="mt-8 inline-block">
          <Button size="lg" className="gap-2">
            Create your account <ArrowRight size={17} />
          </Button>
        </Link>
      </div>
    </section>
  );
}
