"use client";

import React from "react";
import {
  Sidebar,
  SidebarBody,
} from "@/components/ui/sidebar";
import {
  IconPlus,
  IconMessageCircle,
} from "@tabler/icons-react";
import { cn } from "@/lib/utils";

export function AppSidebar() {
  return (
    <Sidebar open={true} animate={false}>
      <SidebarBody className="flex flex-col h-full justify-between gap-0 border-r border-neutral-200 dark:border-neutral-700 bg-white dark:bg-neutral-900 w-[260px] px-4 py-5">
        {/* Top section */}
        <div className="flex flex-col flex-1 overflow-y-auto overflow-x-hidden">
          {/* App name */}
          <div className="mb-5">
            <h1 className="text-lg font-semibold text-neutral-900 dark:text-white tracking-tight">
              AskMyNotes+
            </h1>
          </div>

          {/* Add Subject button */}
          <button
            className={cn(
              "flex items-center gap-2 w-full rounded-lg px-3 py-2.5 text-sm font-medium",
              "text-neutral-700 dark:text-neutral-300",
              "hover:bg-neutral-100 dark:hover:bg-neutral-800",
              "transition-colors duration-150"
            )}
          >
            <IconPlus className="h-4 w-4 shrink-0" />
            <span>Add Subject</span>
          </button>

          {/* Divider */}
          <div className="my-3 h-px bg-neutral-200 dark:bg-neutral-700" />

          {/* Subject list (empty placeholder) */}
          <div className="flex flex-col gap-1">
            <p className="px-3 py-1 text-xs font-medium text-neutral-400 dark:text-neutral-500 uppercase tracking-wider">
              Subjects
            </p>
            {/* Subjects will be rendered here */}
          </div>

          {/* Divider */}
          <div className="my-3 h-px bg-neutral-200 dark:bg-neutral-700" />

          {/* New Chat button */}
          <button
            className={cn(
              "flex items-center gap-2 w-full rounded-lg px-3 py-2.5 text-sm font-medium",
              "text-neutral-700 dark:text-neutral-300",
              "hover:bg-neutral-100 dark:hover:bg-neutral-800",
              "transition-colors duration-150"
            )}
          >
            <IconMessageCircle className="h-4 w-4 shrink-0" />
            <span>New Chat</span>
          </button>

          {/* Chat history section (empty placeholder) */}
          <div className="mt-2 flex flex-col gap-1">
            <p className="px-3 py-1 text-xs font-medium text-neutral-400 dark:text-neutral-500 uppercase tracking-wider">
              Chat History
            </p>
            {/* Chat history items will be rendered here */}
          </div>
        </div>
      </SidebarBody>
    </Sidebar>
  );
}
