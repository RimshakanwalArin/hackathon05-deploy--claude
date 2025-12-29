// [T027] Next.js App Component with Context Providers and Layout
// Global layout and configuration

import type { AppProps } from 'next/app';
import Head from 'next/head';
import React from 'react';
import { ContextProviders } from '@/context';
import { ErrorBoundary, NotificationContainer } from '@/components';

export default function App({ Component, pageProps }: AppProps) {
  return (
    <ContextProviders>
      <ErrorBoundary>
        <Head>
          <meta charset="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
          <meta
            name="description"
            content="Phase V Advanced Cloud Deployment - Task Management Application"
          />
          <title>Task Management - Phase V</title>
        </Head>

        <style jsx global>{`
          * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
          }

          html,
          body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue',
              Arial, sans-serif;
            background-color: #fafafa;
            color: #333;
            line-height: 1.6;
          }

          body {
            padding: 0;
            margin: 0;
          }

          a {
            color: #1976d2;
            text-decoration: none;
          }

          a:hover {
            text-decoration: underline;
          }

          button {
            font-family: inherit;
          }

          input,
          textarea,
          select {
            font-family: inherit;
          }

          /* Scrollbar styling */
          ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
          }

          ::-webkit-scrollbar-track {
            background: #f1f1f1;
          }

          ::-webkit-scrollbar-thumb {
            background: #888;
            border-radius: 4px;
          }

          ::-webkit-scrollbar-thumb:hover {
            background: #555;
          }

          /* Focus visible for accessibility */
          *:focus-visible {
            outline: 2px solid #1976d2;
            outline-offset: 2px;
          }
        `}</style>

        <Component {...pageProps} />
        <NotificationContainer />
      </ErrorBoundary>
    </ContextProviders>
  );
}
