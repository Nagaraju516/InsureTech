import React from 'react';
import Navbar from './Navbar';
import Footer from './Footer';
import SidebarPortalLayout from '../layouts/PortalLayout';

export function PublicLayout({ children }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Navbar />
      <main style={{ flex: 1 }}>{children}</main>
      <Footer />
    </div>
  );
}

export function PortalLayout({ children }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Navbar />
      <div style={{ flex: 1 }}>
        <SidebarPortalLayout>{children}</SidebarPortalLayout>
      </div>
      <Footer />
    </div>
  );
}

export default PortalLayout;
