import subprocess
import shutil
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

class VBoxController:
    def __init__(self, use_mock: bool = True):
        self.vboxmanage_path = shutil.which("VBoxManage")
        self.use_mock = use_mock or self.vboxmanage_path is None
        
        if not self.use_mock and not self.vboxmanage_path:
            logger.warning("VBoxManage not found. Falling back to mock mode.")
            self.use_mock = True

    def _run_command(self, args: List[str]) -> str:
        if self.use_mock:
            logger.info(f"MOCK VBoxManage: {' '.join(args)}")
            return ""
        
        try:
            result = subprocess.run(
                [self.vboxmanage_path] + args,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            logger.error(f"VBoxManage error: {e.stderr}")
            raise Exception(f"VBoxManage failed: {e.stderr}")

    def list_vms(self) -> List[str]:
        """Lists available VMs."""
        if self.use_mock:
            return ["OneSigma_Win10_Base", "OneSigma_Test_VM"]
        
        output = self._run_command(["list", "vms"])
        # Output format: "VM Name" {uuid}
        vms = []
        for line in output.splitlines():
            if '"' in line:
                vms.append(line.split('"')[1])
        return vms

    def start_vm(self, vm_name: str, headless: bool = True):
        """Starts a VM."""
        type_flag = "headless" if headless else "gui"
        logger.info(f"Starting VM: {vm_name} ({type_flag})")
        
        if self.use_mock:
            return
            
        self._run_command(["startvm", vm_name, "--type", type_flag])

    def stop_vm(self, vm_name: str):
        """Stops a VM (poweroff)."""
        logger.info(f"Stopping VM: {vm_name}")
        
        if self.use_mock:
            return

        self._run_command(["controlvm", vm_name, "poweroff"])

    def take_screenshot(self, vm_name: str, output_path: str):
        """Takes a screenshot of the running VM."""
        logger.info(f"Taking screenshot of {vm_name} to {output_path}")
        
        if self.use_mock:
            # Create a dummy image or just log
            with open(output_path, "w") as f:
                f.write("MOCK SCREENSHOT")
            return

        self._run_command(["controlvm", vm_name, "screenshotpng", output_path])
