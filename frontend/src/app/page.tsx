import { redirect } from "next/navigation";

export default function Home() {
  // A biblioteca é a porta de entrada principal do produto.
  redirect("/biblioteca");
}
