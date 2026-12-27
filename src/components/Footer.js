// src/components/Footer.js
import React from 'react';
import './ExperienceCanvas.css';
import './Footer.css';
import MiniClock from './MiniClock';
import { GlobeIcon } from './Room/Icons';
import currentDetails from '../data/currentDetails';

const Footer = ({ children }) => (
  <div className="loading-footer">
    <div className="loading-footer-left">
      <GlobeIcon />
      <div className="loading-footer-left-text">{currentDetails.cityLong}, {currentDetails.country}</div>
    </div>
    <div className="loading-footer-center">
      <div className="loading-footer-center-text"><MiniClock /></div>
    </div>
    <div className="loading-footer-right">{children}</div>
  </div>
);

export default Footer;
