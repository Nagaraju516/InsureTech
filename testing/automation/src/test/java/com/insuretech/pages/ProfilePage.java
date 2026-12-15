package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class ProfilePage extends BasePage {
    private static final By COMPLETENESS_BAR = By.cssSelector("[role='progressbar']");
    private static final By SAVE_PROFILE_BTN = By.xpath("//button[contains(.,'Save Profile')]");

    public ProfilePage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/profile");
    }

    public boolean hasCompletenessMeter() {
        return !driver.findElements(COMPLETENESS_BAR).isEmpty();
    }

    public void clickSaveProfile() {
        click(SAVE_PROFILE_BTN);
    }
}
