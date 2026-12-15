"use client";
import { ApolloProvider } from "@apollo/client";
import { useState } from "react";
import { createApolloClient } from "@/lib/apollo-client";

export function Providers({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => createApolloClient());
  return <ApolloProvider client={client}>{children}</ApolloProvider>;
}
