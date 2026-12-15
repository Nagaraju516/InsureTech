package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class ClaimTrackingPage extends BasePage {
    private static final By SEARCH_INPUT = By.cssSelector("input[aria-label='Search claims']");
    private static final By NEW_CLAIM_LINK = By.linkText("New Claim");

    public ClaimTrackingPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/claims");
    }

    public void searchClaim(String query) {
        type(SEARCH_INPUT, query);
    }

    public boolean hasNewClaimButton() {
        return !driver.findElements(NEW_CLAIM_LINK).isEmpty();
    }
}
