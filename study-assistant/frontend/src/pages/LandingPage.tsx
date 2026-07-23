import { PublicNavbar } from "@/components/layout/PublicNavbar";
import { PublicFooter } from "@/components/layout/PublicFooter";
import { Hero } from "@/components/landing/Hero";
import { Features } from "@/components/landing/Features";
import { HowItWorks } from "@/components/landing/HowItWorks";
import { CallToAction } from "@/components/landing/CallToAction";

export default function LandingPage() {
  return (
    <div className="bg-paper-100">
      <PublicNavbar />
      <Hero />
      <Features />
      <HowItWorks />
      <CallToAction />
      <PublicFooter />
    </div>
  );
}
