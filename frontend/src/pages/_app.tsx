// [T027] Next.js App Component with Context Providers and Layout
// Global layout and configuration with Tailwind CSS

import type { AppProps } from 'next/app';
import Head from 'next/head';
import React from 'react';
import { ContextProviders } from '@/context';
import { ErrorBoundary, NotificationContainer } from '@/components';
import '@/styles/globals.css';

export default function App({ Component, pageProps }: AppProps) {
  return (
    <ContextProviders>
      <ErrorBoundary>
        <Head>
          <meta charSet="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
          <meta
            name="description"
            content="Phase V Advanced Cloud Deployment - Task Management Application"
          />
          <title>Task Management - Phase V</title>
        </Head>

        <Component {...pageProps} />
        <NotificationContainer />
      </ErrorBoundary>
    </ContextProviders>
  );
}
