"use client";
import { ApolloClient, ApolloLink, HttpLink, InMemoryCache, from } from "@apollo/client";

let inMemoryAccessToken: string | null = null;

/** Store the current session's bearer access token in memory for Apollo requests. */
export function setAccessToken(token: string | null): void {
  inMemoryAccessToken = token && token.trim() ? token.trim() : null;
}

/** Read the current bearer access token from memory or browser storage. */
export function getAccessToken(): string | null {
  if (inMemoryAccessToken) {
    return inMemoryAccessToken;
  }
  if (typeof window === "undefined") {
    return null;
  }
  try {
    return (
      window.sessionStorage.getItem("access_token") ||
      window.localStorage.getItem("access_token") ||
      window.localStorage.getItem("token")
    );
  } catch {
    return null;
  }
}

export function createApolloClient() {
  const uri = process.env.NEXT_PUBLIC_GRAPHQL_ENDPOINT || "http://localhost:8000/graphql";

  const authLink = new ApolloLink((operation, forward) => {
    const token = getAccessToken();
    if (token) {
      operation.setContext((prevContext: Record<string, unknown>) => {
        const prevHeaders = (prevContext.headers as Record<string, string> | undefined) ?? {};
        return {
          headers: {
            ...prevHeaders,
            Authorization: `Bearer ${token}`,
          },
        };
      });
    }
    return forward(operation);
  });

  const httpLink = new HttpLink({ uri, credentials: "include" });
  return new ApolloClient({
    link: from([authLink, httpLink]),
    cache: new InMemoryCache(),
  });
}
