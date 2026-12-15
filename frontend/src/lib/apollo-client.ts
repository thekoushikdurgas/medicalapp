"use client";
import { ApolloClient, HttpLink, InMemoryCache } from "@apollo/client";

export function createApolloClient() {
  const uri = process.env.NEXT_PUBLIC_GRAPHQL_ENDPOINT || "http://localhost:8000/graphql";
  return new ApolloClient({ link: new HttpLink({ uri, credentials: "include" }), cache: new InMemoryCache() });
}
