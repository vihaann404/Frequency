import Frequency from "@/components/frequency";
import catalog from "@/data/franchises.json";
import type { Franchise } from "@/lib/collection";

export default function Home() {
  return <Frequency catalog={catalog as Franchise[]} />;
}
